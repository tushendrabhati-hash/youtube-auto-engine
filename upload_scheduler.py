import time
import random

from channels import (
    load_upload_channels,
    eligible_channels,
    seconds_until_next,
)
from state_store import load_state, save_state

# 4–5 hour gap (human behavior)
MIN_GAP = 4 * 60 * 60
MAX_GAP = 5 * 60 * 60


# ---------------- MAIN SCHEDULER ----------------
def get_next_channel():

    state = load_state()
    channels = load_upload_channels()

    if not channels:
        raise Exception("No upload channels found")

    last_uploads = state.get("channel_last_upload", {})

    eligible = eligible_channels(channels, last_uploads, MIN_GAP, MAX_GAP)

    # NONE READY → WAIT
    if not eligible:

        sleep_time = seconds_until_next(channels, last_uploads, MIN_GAP)

        print(f"\n⏳ Waiting {sleep_time//60} minutes before next upload...\n")
        time.sleep(sleep_time)

        return get_next_channel()

    chosen = random.choice(eligible)

    # SAVE TIME
    state.setdefault("channel_last_upload", {})
    state["channel_last_upload"][chosen] = time.time()

    save_state(state)

    return chosen