"""
script_generator.py — Generate a short-form video script using the Groq API.
"""

from groq import Groq
from config import GROQ_API_KEY, GROQ_MODEL


def generate_script(topic: str) -> str:
    """
    Call the Groq API to generate an engaging ~40-second video script
    about the given topic.

    Returns the script text (plain narration, no stage directions).
    """
    client = Groq(api_key=GROQ_API_KEY)

    system_prompt = (
        "You are a professional short-form video scriptwriter. "
        "Your scripts are punchy, engaging, and designed for platforms like "
        "TikTok, YouTube Shorts, and Instagram Reels."
    )

    user_prompt = (
        f"Write a compelling, approximately 40-second narration script about: "
        f'"{topic}".\n\n'
        "Rules:\n"
        "1. Start with a powerful hook in the first sentence.\n"
        "2. Keep sentences short and conversational.\n"
        "3. Use vivid, visual language.\n"
        "4. End with a memorable closing line or call-to-action.\n"
        "5. Output ONLY the narration text — no titles, no scene descriptions, "
        "no stage directions, no quotation marks around the script.\n"
        "6. The script should be roughly 80-120 words (≈ 40 seconds when spoken)."
    )

    try:
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.9,
            max_tokens=300,
            timeout=30,
        )
        script = response.choices[0].message.content.strip()
        return script

    except Exception as e:
        raise RuntimeError(f"Script generation failed: {e}") from e
