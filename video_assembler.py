"""
video_assembler.py — Combine stock footage, TTS audio, and timed captions
into a final 9:16 vertical short-form video using MoviePy v2.
"""

import os

# MoviePy v2 uses direct imports (not moviepy.editor)
from moviepy import (
    VideoFileClip,
    AudioFileClip,
    TextClip,
    CompositeVideoClip,
    concatenate_videoclips,
)
from config import VIDEO_WIDTH, VIDEO_HEIGHT, VIDEO_FPS, SUBTITLE_FONT


def _resize_clip(clip: VideoFileClip) -> VideoFileClip:
    """
    Crop and resize a clip to 1080×1920 (9:16 portrait).
    Center-crops to the target aspect ratio first, then resizes.
    """
    target_aspect = VIDEO_WIDTH / VIDEO_HEIGHT  # 0.5625
    clip_aspect = clip.w / clip.h

    if clip_aspect > target_aspect:
        # Clip is wider than target — crop sides
        new_w = int(clip.h * target_aspect)
        x_center = clip.w / 2
        clip = clip.cropped(
            x1=x_center - new_w / 2,
            x2=x_center + new_w / 2,
        )
    elif clip_aspect < target_aspect:
        # Clip is taller than target — crop top/bottom
        new_h = int(clip.w / target_aspect)
        y_center = clip.h / 2
        clip = clip.cropped(
            y1=y_center - new_h / 2,
            y2=y_center + new_h / 2,
        )

    return clip.resized((VIDEO_WIDTH, VIDEO_HEIGHT))


def _loop_or_trim(clip, target_duration: float):
    """
    Loop the clip if shorter than target_duration, or trim if longer.
    """
    if clip.duration >= target_duration:
        return clip.subclipped(0, target_duration)

    # Loop by concatenating copies
    loops_needed = int(target_duration // clip.duration) + 1
    looped = concatenate_videoclips([clip] * loops_needed)
    return looped.subclipped(0, target_duration)


def _make_subtitle_clips(captions: list[dict], video_duration: float) -> list:
    """
    Create a TextClip for each caption segment.
    Uses MoviePy v2 TextClip API (font_size, text= keyword, etc.).
    """
    subtitle_clips = []

    for cap in captions:
        start = cap["start"]
        end = min(cap["end"], video_duration)
        text = cap["text"]

        if not text.strip():
            continue

        duration = end - start
        if duration <= 0:
            continue

        try:
            txt_clip = (
                TextClip(
                    text=text,
                    font_size=50,
                    color="white",
                    font=SUBTITLE_FONT,
                    stroke_color="black",
                    stroke_width=2,
                    size=(VIDEO_WIDTH - 100, None),
                    method="caption",
                    duration=duration,
                )
                .with_position(("center", VIDEO_HEIGHT * 0.75))
                .with_start(start)
            )
            subtitle_clips.append(txt_clip)
        except Exception as e:
            print(f"   [WARN] Could not create subtitle clip: {e}")
            continue

    return subtitle_clips


def assemble_video(
    audio_path: str,
    video_paths: list[str],
    captions: list[dict],
    output_path: str,
) -> str:
    """
    Build the final video:
      1. Load and resize all stock clips to 9:16
      2. Concatenate them
      3. Loop or trim to match the audio length
      4. Overlay the TTS audio
      5. Burn timed captions
      6. Write to output_path

    Returns the output_path.
    """
    # ── 1. Load audio ──────────────────────────────────────────────────────────
    audio = AudioFileClip(audio_path)
    target_duration = audio.duration
    print(f"   Audio duration: {target_duration:.1f}s")

    # ── 2. Load & resize clips ─────────────────────────────────────────────────
    clips = []
    for vp in video_paths:
        try:
            c = VideoFileClip(vp)
            c = _resize_clip(c)
            clips.append(c)
        except Exception as e:
            print(f"   [WARN] Skipping {os.path.basename(vp)}: {e}")

    if not clips:
        raise RuntimeError("No usable video clips available for assembly.")

    # ── 3. Concatenate & match duration ────────────────────────────────────────
    combined = concatenate_videoclips(clips, method="compose")
    combined = _loop_or_trim(combined, target_duration)

    # ── 4. Set audio ───────────────────────────────────────────────────────────
    combined = combined.with_audio(audio)

    # ── 5. Burn captions ───────────────────────────────────────────────────────
    subtitle_clips = _make_subtitle_clips(captions, target_duration)
    if subtitle_clips:
        final = CompositeVideoClip([combined] + subtitle_clips)
    else:
        final = combined

    # ── 6. Write ───────────────────────────────────────────────────────────────
    print(f"   Rendering video to {output_path} ...")
    final.write_videofile(
        output_path,
        fps=VIDEO_FPS,
        codec="libx264",
        audio_codec="aac",
        logger="bar",
    )

    # Cleanup moviepy resources
    for c in clips:
        c.close()
    audio.close()
    final.close()

    return output_path
