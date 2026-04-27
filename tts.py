"""
tts.py — Convert text to speech using edge-tts (100 % free, no API key needed).
"""

import asyncio
import edge_tts
from config import TTS_VOICE


async def _generate_audio(script: str, output_path: str) -> None:
    """
    Async implementation: uses edge-tts to synthesise speech from *script*
    and save the result as an MP3 file at *output_path*.
    """
    communicate = edge_tts.Communicate(script, TTS_VOICE)
    await communicate.save(output_path)


def generate_audio(script: str, output_path: str) -> str:
    """
    Synchronous wrapper around the async edge-tts call.

    Returns the *output_path* for convenience.
    """
    try:
        # Use the running loop if one exists (e.g. inside Streamlit),
        # otherwise create a new one.
        loop = asyncio.get_event_loop()
        if loop.is_running():
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor() as pool:
                pool.submit(asyncio.run, _generate_audio(script, output_path)).result()
        else:
            loop.run_until_complete(_generate_audio(script, output_path))
    except RuntimeError:
        asyncio.run(_generate_audio(script, output_path))

    return output_path
