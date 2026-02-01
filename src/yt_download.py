import os
from pathlib import Path
import re
import time
from typing import Any, NamedTuple, TypedDict

from yt_dlp import YoutubeDL


class _YouTubeDownload(NamedTuple):
    """
    Tuple of title of the downloaded video plus paths to downloaded video,
    audio and thumbnail.
    """

    title: str
    video_path: Path
    audio_path: Path
    thumbnail_path: Path


def download_youtube_video(tmp_savedir: Path, url: str) -> _YouTubeDownload:
    """
    Downloads video from YouTube.

    Args:
        tmp_savedir (Path): Path of temp folder. This folder must exist and
            cannot contain a directory named `yt_download`.
        url (str): URL of the video to download.
    Returns:
        yt_download (_YouTubeDownload): Name of the downloaded video and paths 
            to downloaded files.
    """
    # Create folder where files will be downloaded
    yt_savedir = tmp_savedir / "yt_download"
    if yt_savedir.exists():
        raise AssertionError("Folder yt_download already exists in tmp folder.")

    os.mkdir(yt_savedir)

    # Download using yt_dlp
    memory = _download_with_retries(retries=3, yt_savedir=yt_savedir, url=url)
    downloaded_files = list(yt_savedir.glob("*"))

    # Find video, audio and thumbnail
    audio_path: Path | None = None
    video_path: Path | None = None
    thumbnail_path: Path | None = None

    for fp in downloaded_files:
        if (
            audio_path is None
            and re.match(rf".*f{memory['audio_id']}\.{memory['audio_ext']}", fp.name)
            is not None
        ):
            audio_path = fp
        elif (
            video_path is None
            and re.match(rf".*f{memory['video_id']}\.{memory['video_ext']}", fp.name)
            is not None
        ):
            video_path = fp
        else:
            assert re.match(r"thumbnail.*", fp.name), "Failed downloading all files."
            thumbnail_path = fp

    assert audio_path is not None, "Failed downloading all files."
    assert video_path is not None, "Failed downloading all files."
    assert thumbnail_path is not None, "Failed downloading all files."

    m = re.match(
        rf"(.*)\.f{memory['video_id']}\.{memory['video_ext']}", video_path.name
    )
    assert m is not None
    title = m.group(1)

    return _YouTubeDownload(
        title=title,
        audio_path=audio_path,
        video_path=video_path,
        thumbnail_path=thumbnail_path,
    )


class _Memory(TypedDict):
    audio_id: str
    audio_ext: str
    video_id: str
    video_ext: str


def _download_with_retries(retries: int, yt_savedir: Path, url: str) -> _Memory:
    """
    Downloads video using yt_dlp. Raises an exception if the downloaded failed
    after the given number of retries.
    """
    memory: _Memory = {
        "audio_id": "",
        "audio_ext": "",
        "video_id": "",
        "video_ext": "",
    }

    ydl_opts: dict[str, Any] = {
        "quiet": True,
        "logger": None,  # TODO: use custom logger
        "format": _format_selector_with_memory(memory),
        "writethumbnail": True,
        "paths": {"home": str(yt_savedir)},
        "outtmpl": {
            "thumbnail": "thumbnail.%(ext)s",
            "default": "%(title)s.f%(format_id)s.%(ext)s",
        },
    }
    for it in range(retries):
        try:
            with YoutubeDL(ydl_opts) as ydl:  # type: ignore
                ydl.download(url_list=[url])
                return memory
        except Exception as e:
            # TODO: log exception, with current iteration
            print("Error:", e)
            if it < retries - 1:
                time.sleep(5.0)
    else:
        raise RuntimeError(f"Could not download after {retries} retries.")


def _format_filter(f: dict[str, Any]) -> bool:
    "Remove undesired formats"
    return not (f.get("has_drm") or f.get("__needs_testing"))


def _video_filter(f: dict[str, Any]) -> bool:
    "Filters video formats with desired quality."
    yes_video = f.get("vcodec") != "none"
    no_audio = f.get("acodec") == "none"
    height = f.get("height")
    lt_height = height is not None and height <= 720

    return _format_filter(f) and yes_video and no_audio and lt_height


def _audio_filter(f: dict[str, Any]) -> bool:
    "Filters audio formats with desired quality."
    no_video = f.get("vcodec") == "none"
    yes_audio = f.get("acodec") != "none"

    return _format_filter(f) and no_video and yes_audio


def _format_selector_with_memory(memory: _Memory):
    # "format": "bv[height<=720],ba"
    def my_format_selector(ctx: dict[str, Any]):
        reversed_formats = ctx["formats"][::-1]

        best_video_format = next(
            (f for f in reversed_formats if _video_filter(f)), None
        )
        best_audio_format = next(
            (f for f in reversed_formats if _audio_filter(f)), None
        )

        if not best_video_format:
            raise RuntimeError("Could not download video - no format available.")

        if not best_audio_format:
            raise RuntimeError("Could not download audio - no format available.")

        memory["video_id"] = best_video_format["format_id"]
        memory["video_ext"] = best_video_format["ext"]
        memory["audio_id"] = best_audio_format["format_id"]
        memory["audio_ext"] = best_video_format["ext"]

        yield best_video_format
        yield best_audio_format

    return my_format_selector
