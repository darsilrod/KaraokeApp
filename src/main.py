import hashlib
import sys
import uuid
from dataclasses import dataclass
from pathlib import Path
from process_audio import process_audio
from yt_download import download_youtube_video
from logging import Logger

# 1. Descargar video -> enlace del vídeo
# 2. Carpeta donde guardar los resultados
# 3. Decidir si borrar los archivos temporales
# 4. Idioma de la canción para reconocimiento


@dataclass
class Config:
    """
    Available configuration options.
    """

    video_url: str
    "URL to download"
    savedir: Path 
    "Directory where results will be saved."
    language: str
    "Language of the lyrics"
    keep_temp: bool
    "Keep intermediary temp files"

# TODO: Most functions that create temp files fail if these folders exist. 
# Optionally, skip these steps if folders already exist. Is this necessary?
# Can these steps ever fail?
def main():
    testing = Config(video_url="", savedir="", language="", keep_temp="")

    # Create 'random' tmp dir from video URL to avoid collisions
    hex_str = hashlib.md5(testing.video_url.encode("utf-8")).hexdigest()
    tmp_dir = testing.savedir / uuid.UUID(hex_str).hex
    
    if tmp_dir.exists():
        raise RuntimeError("Temp folder already exists")

    # Download files - we will work only with the audio until the very end
    yt_download = download_youtube_video(
        url=testing.video_url,
        tmp_savedir=tmp_dir,
    )

    # Process audio and split into music and vocal
    music_vocal = process_audio(
        tmp_savedir=tmp_dir,
        audio_path=yt_download.audio_path,
    )

    # Generate lyrics with timestamps

    # Generate MIDI file from vocals

    # Generate karaoke file

    sys.exit(0)


if __name__ == "__main__":
    main()
