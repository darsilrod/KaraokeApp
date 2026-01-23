from pathlib import Path
from typing import NamedTuple


class MusicVocal(NamedTuple):
    """
    Tuple of paths to music and vocal paths of audio track.
    TODO: which file extension are these files?
    """
    music_path: Path
    vocal_path: Path


def process_audio(tmp_savedir: Path, audio_path: Path) -> MusicVocal:
    """
    Splits audio into music and vocals. Vocal audio is cleaned up.

    Args:
        tmp_savedir (Path): Path of temp folder. This folder must exist and
            cannot contain a directory named `split_audio`.
        audio_path (Path): Path to audio file.
    Returns:
        music_vocal (MusicVocal): Paths to music and vocal files.
    """
    if not tmp_savedir.exists():
        raise AssertionError(f"Savedir path {tmp_savedir} does not exist")

    # Create folder for audio processing
    yt_savedir = tmp_savedir / "split_audio"
    if yt_savedir.exists():
        raise AssertionError("Folder split_audio already exists in tmp folder.")
    
    # Split audio into music and vocals

    # Cleanup vocal filo

    music_path = yt_savedir / "music_audio.mp3" # TODO: file extension
    vocal_path = yt_savedir / "vocal_audio.mp3" # TODO: file extension

    raise NotImplementedError("TODO: implement this")
    return MusicVocal(music_path=music_path, vocal_path=vocal_path)

