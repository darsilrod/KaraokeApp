import os
import shutil
from pathlib import Path
from typing import NamedTuple

import demucs.separate

_DEMUCS_MODEL = "mdx_extra"
_AUDIO_NAME = "audio"


class _MusicVocal(NamedTuple):
    """
    Tuple of paths to music and vocal paths of audio track.
    These files are in .wav format.
    """

    music_path: Path
    vocal_path: Path


def process_audio(tmp_savedir: Path, audio_path: Path) -> _MusicVocal:
    """
    Splits audio into music and vocals.

    Args:
        tmp_savedir (Path): Path of temp folder. This folder must exist and
            cannot contain a directory named `split_audio`.
        audio_path (Path): Path to audio file. The file must exist and the
            parent directory cannot contain a directory named `separated`.
    Returns:
        music_vocal (MusicVocal): Paths to music and vocal files.
    """
    if not audio_path.exists():
        raise AssertionError("Audio path does not exist.")

    # Create folder where audio will be split
    separated_dir = tmp_savedir / "separated"
    if separated_dir.exists():
        raise AssertionError("Folder yt_download already exists in tmp folder.")

    os.mkdir(separated_dir)

    # Copy audio file over to the new folder
    audio_path = Path(shutil.copy(audio_path, separated_dir / _AUDIO_NAME))

    # Split audio into music and vocals
    demucs.separate.main(  # type: ignore
        [
            "--two-stems",
            "vocals",
            "-n",
            _DEMUCS_MODEL,
            str(audio_path.absolute()),
        ]
    )

    # Demucs saves the output in the following folder:
    demucs_dir = separated_dir / _DEMUCS_MODEL / _AUDIO_NAME

    music_path = demucs_dir / "no_vocals.wav"
    vocals_path = demucs_dir / "vocals.wav"

    return _MusicVocal(
        music_path=music_path,
        vocal_path=vocals_path,
    )
