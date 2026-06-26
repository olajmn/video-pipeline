"""
main.py — Video Pipeline

Full pipeline: YouTube URL → frames + transcript (Whisper)

  YouTube URL
      ↓
  downloader.py   → .mp4 saved to output/downloads/
      ↓
  extract_frames  → .jpg screenshots every 10 seconds
      ↓
  transcriber.py  → .txt transcript + .json segments (with timestamps)
      ↓
  video deleted   (transcript and frames are all that's kept)

Output folder structure:
  output/
    <title>/
      frames/        ← frame_0s.jpg, frame_10s.jpg, ...
      transcripts/   ← <title>.txt
      segments/      ← <title>.json  (timestamps for every sentence)

Usage:
  python3 main.py

  Menu options:
    1 → single YouTube URL
    2 → full playlist
    3 → all URLs from videos.txt
"""

import os
from downloader import download_video, download_playlist
from transcriber import transcribe, LANGUAGES
from extract_frames import extract_frames


def ask_language():
    """Ask the user which language to transcribe in. Returns a Whisper code or None."""
    print("\nTranscription language?")
    print("  Press Enter to auto-detect, or type a language name.")
    print("  Examples: norwegian, english, spanish, french, arabic ...\n")

    while True:
        lang_input = input("Language (or Enter to auto-detect): ").strip().lower()

        if lang_input == "":
            print("  → Auto-detecting language")
            return None

        if lang_input in LANGUAGES:
            code = LANGUAGES[lang_input]
            print(f"  → Language set to: {lang_input} ({code})")
            return code

        print(f"  Unknown language '{lang_input}'. Try again, or press Enter to auto-detect.")


def process_file(video_path, language=None):
    """
    Run a single downloaded video through the full pipeline:
    extract frames → transcribe with Whisper → delete video.
    """
    video_name = os.path.splitext(os.path.basename(video_path))[0]
    video_dir  = os.path.join("output", video_name)
    os.makedirs(os.path.join(video_dir, "frames"),      exist_ok=True)
    os.makedirs(os.path.join(video_dir, "transcripts"), exist_ok=True)
    os.makedirs(os.path.join(video_dir, "segments"),    exist_ok=True)

    print(f"\n{'='*50}")
    print(f"Processing: {video_name}")

    print("\n[1/2] Extracting frames...")
    extract_frames(video_path, interval_seconds=10)

    print("\n[2/2] Transcribing with Whisper...")
    transcript, segments = transcribe(video_path, language=language)
    print(f"      {len(transcript)} characters transcribed")

    if os.path.exists(video_path):
        os.remove(video_path)
        print(f"\n  Video deleted (transcript + frames kept)")


def process_url(url, language=None):
    """Download a video from a URL, then run it through the pipeline."""
    print("\nDownloading...")
    files = download_video(url)
    for video_path in files:
        process_file(video_path, language=language)
    print("\nDone!")


def run_batch(language=None):
    """Process all URLs listed in videos.txt."""
    with open("videos.txt", "r") as f:
        links = [l.strip() for l in f if l.strip() and not l.startswith("#")]

    print(f"\nFound {len(links)} URLs in videos.txt")
    for i, url in enumerate(links, 1):
        print(f"\n{'='*50}")
        print(f"Video {i} of {len(links)}")
        process_url(url, language=language)

    print("\nAll videos processed!")


# ── Interactive menu ──────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=== Video Pipeline ===")
    print("Download + frames + Whisper transcription\n")

    language = ask_language()

    while True:
        print("\nWhat would you like to do?")
        print("1 - Single YouTube URL")
        print("2 - Full playlist")
        print("3 - All URLs from videos.txt")
        print("q - Quit")
        choice = input("\nChoice (1/2/3/q): ").strip().lower()

        if choice == "q":
            print("Bye!")
            break

        elif choice == "1":
            while True:
                print("\n" + "-" * 40)
                url = input("Paste YouTube link (or 'q' to go back): ").strip()
                if url.lower() == "q":
                    break
                process_url(url, language=language)

        elif choice == "2":
            playlist_url = input("Paste playlist URL (or 'q' to go back): ").strip()
            if playlist_url.lower() != "q":
                playlist_title, files = download_playlist(playlist_url)
                for video_path in files:
                    process_file(video_path, language=language)

        elif choice == "3":
            run_batch(language=language)

        else:
            print(f"  Unknown choice '{choice}' — please type 1, 2, 3, or q")
