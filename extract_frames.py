"""
extract_frames.py — Frame Extractor

Saves one screenshot every 10 seconds from a video as .jpg files.
These are useful for reviewing content visually without watching the whole video.

Output:
  output/frames/<subfolder>/<video_title>/frame_Xs.jpg

Can be used in two ways:
  1. Imported by main.py (full pipeline: download → frames → transcribe)
  2. Run directly (frames only, skips Whisper)

Run directly:
  python3 extract_frames.py
"""

import os
import cv2
from downloader import download_video, download_playlist

OUTPUT_DIR  = "output"
VIDEOS_FILE = "videos.txt"


def extract_frames(video_path, interval_seconds=10):
    """
    Extract one frame every `interval_seconds` from a video.

    How it works:
      1. Open the video with OpenCV
      2. Read FPS (e.g. 30 fps)
      3. Save every Nth frame — e.g. every 300 frames = every 10 seconds
      4. Name each file by its timestamp: frame_0s.jpg, frame_10s.jpg, ...

    Args:
        video_path:       Path to the .mp4 file
        interval_seconds: How often to save a frame (default: every 10 seconds)

    Returns:
        List of dicts: [{"timestamp": int, "path": str}, ...]
    """
    video_name = os.path.splitext(os.path.basename(video_path))[0]
    frames_dir = os.path.join(OUTPUT_DIR, video_name, "frames")
    os.makedirs(frames_dir, exist_ok=True)

    video          = cv2.VideoCapture(video_path)
    fps            = video.get(cv2.CAP_PROP_FPS)
    frame_interval = int(fps * interval_seconds)

    frames       = []
    frame_number = 0

    print(f"      Extracting frames every {interval_seconds} seconds...")

    while True:
        success, frame = video.read()
        if not success:
            break

        if frame_number % frame_interval == 0:
            timestamp = int(frame_number / fps)
            filepath  = os.path.join(frames_dir, f"frame_{timestamp}s.jpg")
            cv2.imwrite(filepath, frame)
            frames.append({"timestamp": timestamp, "path": filepath})

        frame_number += 1

    video.release()
    print(f"      {len(frames)} frames saved → {frames_dir}")
    return frames


def process_video(video_path):
    """Extract frames from a video, then delete the video file."""
    title = os.path.splitext(os.path.basename(video_path))[0]
    print(f"\n{'='*50}")
    print(f"Video: {title}")
    extract_frames(video_path, interval_seconds=10)
    os.remove(video_path)
    print(f"  Video deleted (frames kept)")


# ── Standalone menu ───────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== Frame Extractor (no Whisper) ===\n")

    while True:
        print("\nWhat would you like to do?")
        print("1 - All videos from videos.txt")
        print("2 - Playlist URL")
        print("3 - Enter URLs one by one")
        print("q - Quit")
        choice = input("\nChoice (1/2/3/q): ").strip().lower()

        if choice == "q":
            print("Bye!")
            break

        elif choice == "1":
            with open(VIDEOS_FILE, "r") as f:
                urls = [l.strip() for l in f if l.strip() and not l.startswith("#")]
            print(f"\nFound {len(urls)} URLs in videos.txt")
            for i, url in enumerate(urls, 1):
                print(f"\nVideo {i}/{len(urls)}")
                try:
                    files = download_video(url)
                    for path in files:
                        process_video(path)
                except Exception as e:
                    print(f"  ERROR: {e}")

        elif choice == "2":
            url = input("Paste playlist URL (or 'q' to go back): ").strip()
            if url.lower() != "q":
                playlist_title, files = download_playlist(url)
                for i, path in enumerate(files, 1):
                    print(f"\nVideo {i}/{len(files)}")
                    process_video(path)

        elif choice == "3":
            while True:
                url = input("\nPaste YouTube link (or 'q' to go back): ").strip()
                if url.lower() == "q":
                    break
                try:
                    files = download_video(url)
                    for path in files:
                        process_video(path)
                except Exception as e:
                    print(f"  ERROR: {e}")

        else:
            print(f"  Unknown choice '{choice}' — please type 1, 2, 3, or q")

    print("\nDone!")
