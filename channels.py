import random
import time

from state_store import load_json

UPLOAD_CHANNELS_FILE = "upload_channels.json"


def load_upload_channels():
    """Load upload channels, supporting both list and {"channels": [...]} formats."""

    data = load_json(UPLOAD_CHANNELS_FILE, {"channels": []})

    if isinstance(data, list):
        return data

    if isinstance(data, dict):
        return data.get("channels", [])

    return []


def eligible_channels(channels, last_uploads, min_gap, max_gap):
    """Channels whose time since last upload exceeds a random gap in [min_gap, max_gap]."""

    now = time.time()
    eligible = []

    for ch in channels:
        last_time = last_uploads.get(ch, 0)
        required_gap = random.randint(min_gap, max_gap)

        if now - last_time >= required_gap:
            eligible.append(ch)

    return eligible


def seconds_until_next(channels, last_uploads, min_gap):
    """Seconds to wait until at least one channel becomes eligible (min 60)."""

    now = time.time()

    waits = [
        (last_uploads.get(ch, 0) + min_gap) - now
        for ch in channels
    ]

    return max(60, int(min(waits)))
