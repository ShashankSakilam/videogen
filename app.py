"""
app.py — Streamlit web UI for the Text-to-Video AI Generator.

Run with:
    streamlit run app.py
"""

import os
import shutil
import streamlit as st
from config import validate_keys, TEMP_DIR, OUTPUT_DIR

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Video Generator",
    page_icon="🎬",
    layout="centered",
)

# ── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown(
    """
    <style>
    .stApp {
        max-width: 800px;
        margin: 0 auto;
    }
    .step-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 700;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def cleanup():
    if TEMP_DIR.exists():
        shutil.rmtree(TEMP_DIR, ignore_errors=True)
        TEMP_DIR.mkdir(exist_ok=True)


def main():
    st.title("🎬 AI Text-to-Video Generator")
    st.markdown(
        "Enter a topic below and this tool will **automatically** generate a "
        "short-form video complete with AI narration, stock footage, and subtitles."
    )

    # ── Validate API keys ──────────────────────────────────────────────────────
    try:
        validate_keys()
    except SystemExit:
        st.error(
            "❌ Missing API keys!  Create a `.env` file with your "
            "`GROQ_API_KEY` and `PEXELS_API_KEY`.  See `.env.example`."
        )
        st.stop()

    # ── Input ──────────────────────────────────────────────────────────────────
    topic = st.text_input(
        "Video Topic",
        placeholder="e.g. The mystery of black holes",
    )

    generate_button = st.button("🚀 Generate Video", type="primary", use_container_width=True)

    if generate_button and topic.strip():
        progress = st.progress(0, text="Starting …")
        status = st.empty()

        try:
            # ── Step 1 ─────────────────────────────────────────────────────────
            progress.progress(5, text="Step 1/6 — Generating script …")
            status.info("✍️ Writing the narration script with AI …")

            from script_generator import generate_script
            script = generate_script(topic.strip())

            with st.expander("📝 Generated Script", expanded=False):
                st.write(script)

            # ── Step 2 ─────────────────────────────────────────────────────────
            progress.progress(20, text="Step 2/6 — Generating voiceover …")
            status.info("🎙️ Converting script to speech …")

            from tts import generate_audio
            audio_path = str(TEMP_DIR / "voiceover.mp3")
            generate_audio(script, audio_path)

            # ── Step 3 ─────────────────────────────────────────────────────────
            progress.progress(35, text="Step 3/6 — Transcribing audio …")
            status.info("📝 Generating timed captions with Whisper …")

            from captions import generate_timed_captions
            captions = generate_timed_captions(audio_path)

            with st.expander(f"💬 {len(captions)} Caption Segments", expanded=False):
                for cap in captions:
                    st.text(f"[{cap['start']:.1f}s – {cap['end']:.1f}s]  {cap['text']}")

            # ── Step 4 ─────────────────────────────────────────────────────────
            progress.progress(50, text="Step 4/6 — Extracting keywords …")
            status.info("🔑 Extracting visual search keywords …")

            from keywords import generate_keywords
            kw = generate_keywords(script)

            with st.expander("🔍 Search Keywords", expanded=False):
                st.write(", ".join(kw))

            # ── Step 5 ─────────────────────────────────────────────────────────
            progress.progress(65, text="Step 5/6 — Downloading stock footage …")
            status.info("🎥 Fetching B-roll from Pexels …")

            from pexels import fetch_pexels_videos
            video_paths = fetch_pexels_videos(kw)

            # ── Step 6 ─────────────────────────────────────────────────────────
            progress.progress(80, text="Step 6/6 — Assembling video …")
            status.info("🎞️ Assembling and rendering final video …")

            from video_assembler import assemble_video
            output_path = str(OUTPUT_DIR / "final_video.mp4")
            assemble_video(audio_path, video_paths, captions, output_path)

            progress.progress(100, text="✅ Complete!")
            status.success("🎬 Your video is ready!")

            # ── Preview & download ─────────────────────────────────────────────
            st.video(output_path)

            with open(output_path, "rb") as f:
                st.download_button(
                    label="⬇️ Download Video",
                    data=f,
                    file_name="ai_generated_video.mp4",
                    mime="video/mp4",
                    use_container_width=True,
                )

        except Exception as e:
            st.error(f"❌ An error occurred: {e}")

        finally:
            cleanup()

    elif generate_button:
        st.warning("Please enter a topic first.")

    # ── Footer ─────────────────────────────────────────────────────────────────
    st.markdown("---")
    st.caption(
        "Built with Groq · Edge-TTS · Whisper · Pexels · MoviePy · Streamlit"
    )


if __name__ == "__main__":
    main()
