"""
main.py -- CLI orchestrator for the Text-to-Video AI Generator pipeline.

Usage:
    python main.py
"""

import os
import sys
import shutil
import time

# Fix Windows console encoding for Unicode output
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

from config import validate_keys, TEMP_DIR, OUTPUT_DIR
from script_generator import generate_script
from tts import generate_audio
from captions import generate_timed_captions
from keywords import generate_keywords
from pexels import fetch_pexels_videos
from video_assembler import assemble_video


def _log(step: int, total: int, msg: str):
    print(f"\n{'='*60}")
    print(f"  Step {step}/{total} -- {msg}")
    print(f"{'='*60}")


def cleanup():
    """Remove temporary files."""
    if TEMP_DIR.exists():
        shutil.rmtree(TEMP_DIR, ignore_errors=True)
        TEMP_DIR.mkdir(exist_ok=True)
    print("\n[CLEANUP] Temporary files cleaned up.")


def run_pipeline(topic: str) -> str:
    """
    Execute the full text-to-video pipeline for the given *topic*.

    Returns the path to the final rendered video.
    """
    total_steps = 6
    start_time = time.time()

    # -- Step 1: Generate script ------------------------------------------------
    _log(1, total_steps, "Generating script with Groq ...")
    script = generate_script(topic)
    print(f"\n[SCRIPT]\n{script}\n")

    # -- Step 2: Generate voiceover ---------------------------------------------
    _log(2, total_steps, "Generating voiceover with Edge-TTS ...")
    audio_path = str(TEMP_DIR / "voiceover.mp3")
    generate_audio(script, audio_path)
    print(f"   [OK] Audio saved -> {audio_path}")

    # -- Step 3: Generate timed captions ----------------------------------------
    _log(3, total_steps, "Transcribing audio with Whisper ...")
    captions = generate_timed_captions(audio_path)
    print(f"   [OK] {len(captions)} caption segments generated:")
    for cap in captions:
        print(f"      [{cap['start']:.1f}s - {cap['end']:.1f}s] {cap['text']}")

    # -- Step 4: Extract keywords -----------------------------------------------
    _log(4, total_steps, "Extracting visual keywords with Groq ...")
    kw = generate_keywords(script)
    print(f"   [OK] Keywords: {kw}")

    # -- Step 5: Fetch stock footage --------------------------------------------
    _log(5, total_steps, "Downloading stock footage from Pexels ...")
    video_paths = fetch_pexels_videos(kw)
    print(f"   [OK] Downloaded {len(video_paths)} clips")

    # -- Step 6: Assemble final video -------------------------------------------
    _log(6, total_steps, "Assembling final video ...")
    output_path = str(OUTPUT_DIR / "final_video.mp4")
    assemble_video(audio_path, video_paths, captions, output_path)
    print(f"   [OK] Video saved -> {output_path}")

    elapsed = time.time() - start_time
    print(f"\n[DONE] Total time: {elapsed:.1f}s")
    print(f"   Output: {output_path}")

    return output_path


def main():
    validate_keys()

    print("=" * 60)
    print("  Text-to-Video AI Generator")
    print("=" * 60)

    topic = input("\nEnter a video topic: ").strip()
    if not topic:
        print("[ERROR] No topic provided. Exiting.")
        sys.exit(1)

    try:
        run_pipeline(topic)
    except Exception as e:
        print(f"\n[ERROR] Pipeline failed: {e}")
        sys.exit(1)
    finally:
        cleanup()


if __name__ == "__main__":
    main()
