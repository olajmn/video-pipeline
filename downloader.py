"""
downloader.py — YouTube Video Downloader

Wraps yt-dlp to give the rest of the pipeline a simple interface:
give it a URL, get back a list of local file paths.

yt-dlp handles everything: finding the best quality, merging video+audio,
retrying on errors, etc. No API key needed — completely free.
"""

import yt_dlp
import os

DOWNLOAD_FOLDER = "output"


def download_video(url):
    """
    Download a single YouTube video to output/downloads/.

    Returns a list of local file paths (usually just one item).
    """
    os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)

    options = {
        "outtmpl":    os.path.join(DOWNLOAD_FOLDER, "%(title)s.%(ext)s"),
        "format":     "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
        "noplaylist": True,
    }

    files = []
    with yt_dlp.YoutubeDL(options) as ydl:
        info = ydl.extract_info(url, download=True)
        if "entries" in info:
            for entry in info["entries"]:
                if entry:
                    files.append(ydl.prepare_filename(entry))
        else:
            files.append(ydl.prepare_filename(info))

    return files


def download_playlist(url):
    """
    Download ALL videos in a YouTube playlist.

    Returns: (playlist_title: str, file_paths: list)
    """
    os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)

    # Step 1: fetch metadata only (to print title + count before downloading)
    with yt_dlp.YoutubeDL({"quiet": True, "ignoreerrors": True}) as ydl:
        info = ydl.extract_info(url, download=False)
        if not info:
            return "playlist", []
        playlist_title = info.get("title", "playlist").strip()

    entries = [e for e in info.get("entries", []) if e]
    print(f"  Playlist: '{playlist_title}'")
    print(f"  Videos:   {len(entries)}")

    # Step 2: download all videos
    options = {
        "outtmpl":      os.path.join(DOWNLOAD_FOLDER, "%(title)s.%(ext)s"),
        "format":       "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
        "noplaylist":   False,
        "ignoreerrors": True,
    }

    files = []
    with yt_dlp.YoutubeDL(options) as ydl:
        info = ydl.extract_info(url, download=True)
        for entry in info.get("entries", []):
            if entry:
                files.append(ydl.prepare_filename(entry))

    return playlist_title, files
