import time
import random

from auto_heal import is_channel_resting
from shadow_detector import check_shadow_status
from channels import (
    load_upload_channels,
    eligible_channels,
    seconds_until_next,
)
from state_store import load_state, save_state

MIN_UPLOAD_GAP = 4 * 60 * 60   # 4 hours
MAX_UPLOAD_GAP = 5 * 60 * 60   # human random gap


# ---------------- FILTER CHANNEL HEALTH ----------------
def filter_channels(channels):

    healthy = []

    for ch in channels:

        # auto heal cooldown check
        if is_channel_resting(ch):
            continue

        # shadowban detection
        if check_shadow_status(ch):
            continue

        healthy.append(ch)

    return healthy


# ---------------- SMART CHANNEL PICKER ----------------
def get_best_channel():

    channels = load_upload_channels()

    if not channels:
        raise Exception("❌ No upload channels configured")

    channels = filter_channels(channels)

    if not channels:
        raise Exception("❌ All channels resting or shadowed")

    state = load_state()
    last_uploads = state.get("channel_last_upload", {})

    # -------- WAIT LOOP (SAFE) --------
    while True:

        eligible = eligible_channels(
            channels,
            last_uploads,
            MIN_UPLOAD_GAP,
            MAX_UPLOAD_GAP
        )

        if eligible:
            break

        sleep_time = seconds_until_next(
            channels,
            last_uploads,
            MIN_UPLOAD_GAP
        )

        print(f"\n⏳ Waiting {sleep_time//60} minutes before next upload...\n")
        time.sleep(sleep_time)

    # -------- SELECT CHANNEL --------
    chosen = random.choice(eligible)

    state.setdefault("channel_last_upload", {})
    state["channel_last_upload"][chosen] = time.time()

    save_state(state)

    print(f"📡 Selected channel → {chosen}")

    return chosen