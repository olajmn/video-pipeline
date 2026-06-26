# Video Pipeline

Download YouTube videos, extract screenshots every 10 seconds, and transcribe the audio — all locally, no API keys needed.

## What it does

```
YouTube URL
    ↓
Download video (.mp4)
    ↓
Extract frames every 10s (.jpg)
    ↓
Transcribe audio with Whisper AI (.txt + .json with timestamps)
    ↓
Video deleted (only frames and transcript are kept)
```

## Requirements

- Python 3.8+
- FFmpeg (required by Whisper to read audio)

### Install FFmpeg

**Mac:**
```bash
brew install ffmpeg
```

**Windows:**
1. Download from https://ffmpeg.org/download.html
2. Extract the folder
3. Add the `bin` folder to your system PATH

**Linux:**
```bash
sudo apt install ffmpeg
```

## Installation

```bash
git clone https://github.com/YOUR_USERNAME/video-pipeline.git
cd video-pipeline
pip install -r requirements.txt
```

## Usage

```bash
python main.py        # Windows
python3 main.py       # Mac / Linux
```

You'll get a menu:

```
1 - Single YouTube URL
2 - Full playlist
3 - All URLs from videos.txt
```

**Batch mode:** paste YouTube links into `videos.txt` (one per line), then choose option 3.

## Output

```
output/
  transcripts/   ← full transcript as .txt
  segments/      ← transcript with timestamps as .json
  frames/        ← screenshots every 10 seconds as .jpg
```

You can optionally organize everything into a subfolder (e.g. "python course") — the program will ask.

## Notes

- Whisper runs 100% locally — no internet needed after setup, no cost, no API key
- The Whisper model (~140 MB) is downloaded automatically the first time you run it
- If the program crashes mid-way, already-completed transcripts are skipped on retry
