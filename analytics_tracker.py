import time

from analytics_common import fetch_views
from stats_store import append_stat
from state_store import load_state, save_state


# ---------------- RECORD PERFORMANCE ----------------
# ⚠ NO SLEEP HERE (scheduler handles timing)
def record_performance(channel, video_id):

    views = fetch_views(channel, video_id)

    print(f"📈 Views collected → {views}")

    state = load_state()

    hour = str(int(time.strftime("%H")))

    append_stat(state, channel, hour, views)

    save_state(state)

    print("🧠 Upload intelligence updated")
