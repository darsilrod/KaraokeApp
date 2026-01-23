import os
from pathlib import Path
from typing import NamedTuple
from yt_dlp import YoutubeDL


class VideoAudio(NamedTuple):
    """
    Tuple of paths to video and audio of a downloaded video.
    TODO: which file extension are these files?
    """

    video_path: Path
    audio_path: Path


def download_youtube_video(tmp_savedir: Path, url: str) -> VideoAudio:
    """
    Downloads video from YouTube.

    Args:
        tmp_savedir (Path): Path of temp folder. This folder must exist and
            cannot contain a directory named `yt_download`.
        url (str): URL of the video to download.
    Returns:
        video_audio (VideoAudio): Paths to downloaded audio and video.
    """
    if not tmp_savedir.exists():
        raise AssertionError(f"Savedir path {tmp_savedir} does not exist")

    # Create folder for video and audio
    yt_savedir = tmp_savedir / "yt_download"
    if yt_savedir.exists():
        raise AssertionError("Folder yt_download already exists in tmp folder.")

    os.mkdir(yt_savedir)

    # Download using yt_dlp

    # Save audio and video
    audio_path = yt_savedir / "audio.mp3"  # TODO: file extension
    video_path = yt_savedir / "video.mp4"  # TODO: file extension

    raise NotImplementedError("TODO: finish this")
    return VideoAudio(audio_path=audio_path, video_path=video_path)

def _download(url: str) -> VideoAudio:

    ydl_opts = {
        'format': 'm4a/bestaudio/best',
        'postprocessors': [{  # Extract audio using ffmpeg
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'm4a',
        }]
    }
    with YoutubeDL(ydl_opts) as ydl:
        ydl.download()

    pass
