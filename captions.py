"""
captions.py — Generate timed captions from an audio file using OpenAI Whisper (local).
"""

import whisper
from config import WHISPER_MODEL


def generate_timed_captions(audio_path: str) -> list[dict]:
    """
    Transcribe *audio_path* with Whisper and return segment-level captions.

    Returns a list of dicts:
        [{"text": "...", "start": 0.0, "end": 2.4}, ...]
    """
    print("   Loading Whisper model …")
    model = whisper.load_model(WHISPER_MODEL)

    print("   Transcribing audio …")
    result = model.transcribe(audio_path, fp16=False)

    captions = []
    for segment in result.get("segments", []):
        captions.append(
            {
                "text": segment["text"].strip(),
                "start": round(segment["start"], 2),
                "end": round(segment["end"], 2),
            }
        )

    return captions
