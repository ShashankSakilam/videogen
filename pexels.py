"""
pexels.py — Search and download portrait HD stock videos from Pexels.
"""

import os
import requests
from config import PEXELS_API_KEY, TEMP_DIR

PEXELS_SEARCH_URL = "https://api.pexels.com/videos/search"


def _download_file(url: str, dest: str) -> str:
    """Stream-download a file from *url* to *dest*."""
    with requests.get(url, stream=True, timeout=60) as r:
        r.raise_for_status()
        with open(dest, "wb") as f:
            for chunk in r.iter_content(chunk_size=8192):
                f.write(chunk)
    return dest


def fetch_pexels_videos(keywords: list[str]) -> list[str]:
    """
    For each keyword, search the Pexels Video API for a portrait-orientation,
    HD-quality video.  Download the best matching file into TEMP_DIR.

    Returns a list of local file paths to the downloaded .mp4 files.
    """
    headers = {"Authorization": PEXELS_API_KEY}
    downloaded: list[str] = []

    for idx, keyword in enumerate(keywords):
        print(f"   [{idx + 1}/{len(keywords)}] Searching Pexels for: \"{keyword}\"")

        try:
            resp = requests.get(
                PEXELS_SEARCH_URL,
                headers=headers,
                params={
                    "query": keyword,
                    "orientation": "portrait",
                    "size": "medium",
                    "per_page": 1,
                },
                timeout=30,
            )
            resp.raise_for_status()
            data = resp.json()

            videos = data.get("videos", [])
            if not videos:
                print(f"   [WARN] No results for \"{keyword}\", skipping.")
                continue

            # Pick the best HD video file from the first result
            video = videos[0]
            video_files = video.get("video_files", [])

            # Prefer HD quality, portrait aspect
            chosen = None
            for vf in video_files:
                w = vf.get("width", 0)
                h = vf.get("height", 0)
                if h >= 720 and h > w:          # portrait
                    chosen = vf
                    break

            # Fallback: just pick the first file
            if not chosen and video_files:
                chosen = video_files[0]

            if not chosen:
                print(f"   [WARN] No suitable file for \"{keyword}\", skipping.")
                continue

            download_url = chosen["link"]
            dest = os.path.join(str(TEMP_DIR), f"pexels_{idx}.mp4")

            print(f"   [DL] Downloading video ({chosen.get('width')}x{chosen.get('height')}) ...")
            _download_file(download_url, dest)
            downloaded.append(dest)

        except requests.RequestException as e:
            print(f"   [WARN] Pexels request failed for \"{keyword}\": {e}")
            continue

    if not downloaded:
        raise RuntimeError(
            "Could not download any stock footage from Pexels. "
            "Check your PEXELS_API_KEY and internet connection."
        )

    return downloaded
