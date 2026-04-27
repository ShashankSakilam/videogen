# 🎬 AI Text-to-Video Generator

An AI-powered pipeline that automatically generates short-form videos from a text topic. The system writes a narration script, converts it to speech, fetches relevant stock footage, and assembles everything into a final video with subtitles.

## ✨ Features

- **AI Script Generation** — Generates narration scripts using Groq (LLaMA 3.3 70B)
- **Text-to-Speech** — Converts scripts to natural-sounding voiceover using Edge-TTS
- **Auto Captioning** — Generates timed subtitles using OpenAI Whisper
- **Stock Footage** — Automatically fetches relevant B-roll from Pexels
- **Video Assembly** — Composes everything into a final video with MoviePy
- **Dual Interface** — Use via CLI (`main.py`) or web UI (`app.py` with Streamlit)

## 🏗️ Architecture

```
Topic → Script (Groq) → Voiceover (Edge-TTS) → Captions (Whisper)
                                                      ↓
                            Final Video ← Assembly (MoviePy) ← Stock Footage (Pexels)
```

## 📁 Project Structure

```
videogen/
├── app.py                 # Streamlit web UI
├── main.py                # CLI entry point
├── config.py              # Central configuration & environment setup
├── script_generator.py    # AI script generation (Groq)
├── tts.py                 # Text-to-Speech (Edge-TTS)
├── captions.py            # Whisper transcription for timed captions
├── keywords.py            # Keyword extraction for stock footage search
├── pexels.py              # Pexels API integration for stock video
├── video_assembler.py     # Final video composition (MoviePy)
├── requirements.txt       # Python dependencies
├── .env.example           # Environment variable template
└── setup_imagemagick.md   # ImageMagick installation guide
```

## 🚀 Getting Started

### Prerequisites

- **Python 3.9+**
- **ImageMagick** — Required by MoviePy for text/subtitle rendering.  
  See [`setup_imagemagick.md`](setup_imagemagick.md) for installation instructions.
- **FFmpeg** — Auto-downloaded via `imageio-ffmpeg` if not already on PATH.

### 1. Clone the Repository

```bash
git clone https://github.com/ShashankSakilam/videogen.git
cd videogen
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Set Up Environment Variables

```bash
cp .env.example .env
```

Edit `.env` and add your API keys:

| Variable         | Description                                                    |
|------------------|----------------------------------------------------------------|
| `GROQ_API_KEY`   | Get a free key at [console.groq.com](https://console.groq.com/keys) |
| `PEXELS_API_KEY` | Get a free key at [pexels.com/api](https://www.pexels.com/api/new/) |

### 5. Run the Application

**Option A — Web UI (Streamlit)**

```bash
streamlit run app.py
```

Open the URL shown in the terminal (usually `http://localhost:8501`).

**Option B — Command Line**

```bash
python main.py
```

Follow the prompt to enter a topic, then sit back while the pipeline runs.

## 🛠️ Tech Stack

| Component         | Technology                    |
|-------------------|-------------------------------|
| Script Generation | Groq API (LLaMA 3.3 70B)     |
| Text-to-Speech    | Edge-TTS                      |
| Transcription     | OpenAI Whisper                |
| Stock Footage     | Pexels API                    |
| Video Editing     | MoviePy + ImageMagick         |
| Web Interface     | Streamlit                     |

## 📄 License

This project is for educational and personal use.
