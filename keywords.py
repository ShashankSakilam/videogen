"""
keywords.py — Extract visual B-roll search keywords from a script using Groq.
"""

import json
import re
from groq import Groq
from config import GROQ_API_KEY, GROQ_MODEL


def generate_keywords(script: str) -> list[str]:
    """
    Send the script to the Groq API and ask for 4-5 highly visual,
    distinct search queries suitable for finding B-roll stock footage.

    Returns a Python list of keyword strings.
    """
    client = Groq(api_key=GROQ_API_KEY)

    prompt = (
        "You are a video editor assistant. Given the following narration script, "
        "extract exactly 5 highly visual, distinct, and specific search queries "
        "that can be used to find relevant B-roll stock video footage.\n\n"
        "Rules:\n"
        "1. Each query should describe a concrete, filmable scene or object.\n"
        "2. Avoid abstract concepts — focus on what a camera can actually capture.\n"
        "3. Return ONLY a JSON array of strings, nothing else.\n\n"
        f"Script:\n\"\"\"\n{script}\n\"\"\"\n\n"
        "Output example: [\"sunset over ocean\", \"person typing on laptop\", ...]"
    )

    try:
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=200,
            timeout=30,
        )
        raw = response.choices[0].message.content.strip()

        # Try to parse the JSON array directly
        try:
            keywords = json.loads(raw)
            if isinstance(keywords, list):
                return [str(k) for k in keywords]
        except json.JSONDecodeError:
            pass

        # Fallback: extract anything that looks like a JSON array
        match = re.search(r"\[.*?\]", raw, re.DOTALL)
        if match:
            keywords = json.loads(match.group())
            return [str(k) for k in keywords]

        # Last resort: split by newlines / commas
        keywords = [line.strip().strip('"').strip("'") for line in raw.split("\n") if line.strip()]
        return keywords[:5]

    except Exception as e:
        raise RuntimeError(f"Keyword extraction failed: {e}") from e
