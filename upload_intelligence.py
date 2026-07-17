import random
import time

from stats_store import append_stat
from state_store import load_state, save_state


# ---------------- RECORD PERFORMANCE ----------------
def record_upload(channel, score=None):

    state = load_state()

    hour = int(time.strftime("%H"))

    # fallback synthetic score (until analytics updates real value)
    if score is None:
        score = random.randint(1500, 3000)

    append_stat(state, channel, hour, score)

    save_state(state)


# ---------------- PICK BEST HOUR ----------------
def get_best_hour(channel):

    state = load_state()

    stats = state.get("upload_stats", {}).get(channel, {})

    # fallback schedule
    if not stats:
        return random.choice([6, 18, 23])

    avg_scores = {}

    for hour, values in stats.items():

        if not values:
            continue

        # recent-weight average
        avg_scores[int(hour)] = sum(values) / len(values)

    if not avg_scores:
        return random.choice([6, 18, 23])

    best = max(avg_scores, key=avg_scores.get)

    return best