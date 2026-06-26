"""
transcriber.py — Audio-to-Text Transcription (Whisper AI)

Converts a video file's audio into two output files:
  1. .txt  — full transcript as plain text
  2. .json — transcript split into timed segments:
             [{"start": 0.0, "end": 5.3, "text": "Welcome..."}, ...]

Whisper runs 100% locally on your machine — no internet, no API, no cost.
The model is downloaded once (~140MB for "base") and then cached.

Output folder structure:
  output/
    <video_title>/
      transcripts/<video_title>.txt
      segments/<video_title>.json
"""

import whisper
import os
import json

OUTPUT_DIR = "output"

LANGUAGES = {
    "afrikaans": "af",
    "albanian": "sq",
    "amharic": "am",
    "arabic": "ar",
    "armenian": "hy",
    "azerbaijani": "az",
    "basque": "eu",
    "belarusian": "be",
    "bengali": "bn",
    "bosnian": "bs",
    "bulgarian": "bg",
    "catalan": "ca",
    "chinese": "zh",
    "croatian": "hr",
    "czech": "cs",
    "danish": "da",
    "dutch": "nl",
    "english": "en",
    "estonian": "et",
    "finnish": "fi",
    "french": "fr",
    "galician": "gl",
    "georgian": "ka",
    "german": "de",
    "greek": "el",
    "gujarati": "gu",
    "hausa": "ha",
    "hebrew": "he",
    "hindi": "hi",
    "hungarian": "hu",
    "icelandic": "is",
    "indonesian": "id",
    "italian": "it",
    "japanese": "ja",
    "kannada": "kn",
    "kazakh": "kk",
    "khmer": "km",
    "korean": "ko",
    "latvian": "lv",
    "lithuanian": "lt",
    "macedonian": "mk",
    "malay": "ms",
    "malayalam": "ml",
    "maltese": "mt",
    "maori": "mi",
    "marathi": "mr",
    "mongolian": "mn",
    "nepali": "ne",
    "norwegian": "no",
    "persian": "fa",
    "polish": "pl",
    "portuguese": "pt",
    "punjabi": "pa",
    "romanian": "ro",
    "russian": "ru",
    "serbian": "sr",
    "sinhala": "si",
    "slovak": "sk",
    "slovenian": "sl",
    "somali": "so",
    "spanish": "es",
    "swahili": "sw",
    "swedish": "sv",
    "tagalog": "tl",
    "tamil": "ta",
    "telugu": "te",
    "thai": "th",
    "turkish": "tr",
    "ukrainian": "uk",
    "urdu": "ur",
    "uzbek": "uz",
    "vietnamese": "vi",
    "welsh": "cy",
    "yiddish": "yi",
    "yoruba": "yo",
}

# Loaded once and reused for the rest of the session
_model = None


def load_model():
    """Load Whisper 'base' model (only happens once per session)."""
    global _model
    if _model is None:
        print("      Loading Whisper model (first time only, ~10 seconds)...")
        _model = whisper.load_model("base")
    return _model


def transcribe(video_path, language=None):
    """
    Transcribe audio from a video file and save results to output/<title>/.

    Smart caching: if the transcript already exists on disk, it's loaded
    instead of re-running Whisper — so a crash won't make you start over.

    Args:
        video_path: Local path to the .mp4 file
        language:   Whisper language code e.g. "no", "en" — or None for auto-detect

    Returns:
        (text: str, segments: list)
    """
    video_name      = os.path.splitext(os.path.basename(video_path))[0]
    video_dir       = os.path.join(OUTPUT_DIR, video_name)
    transcripts_dir = os.path.join(video_dir, "transcripts")
    segments_dir    = os.path.join(video_dir, "segments")
    os.makedirs(transcripts_dir, exist_ok=True)
    os.makedirs(segments_dir,    exist_ok=True)

    txt_path  = os.path.join(transcripts_dir, video_name + ".txt")
    json_path = os.path.join(segments_dir,    video_name + ".json")

    # If both files already exist, skip Whisper entirely
    if os.path.exists(txt_path) and os.path.exists(json_path):
        print(f"      Transcript already exists, skipping Whisper...")
        with open(txt_path, "r", encoding="utf-8") as f:
            text = f.read()
        with open(json_path, "r", encoding="utf-8") as f:
            segments = json.load(f)
        return text, segments

    # Run Whisper
    m = load_model()
    if language:
        print(f"      Transcribing in {language}...")
    else:
        print(f"      Transcribing (auto-detecting language)...")
    result   = m.transcribe(video_path, language=language)
    text     = result["text"]
    segments = result["segments"]

    # Save to disk
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(text)
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(segments, f, ensure_ascii=False, indent=2)

    print(f"      Saved: {txt_path}")
    return text, segments
