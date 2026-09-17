import time

from analytics_common import fetch_views
from stats_store import append_stat
from state_store import load_state, save_state


# ---------- ADD JOB ----------
def schedule_analytics(channel, video_id):

    state = load_state()

    state.setdefault("pending_analytics", [])

    # ✅ prevent duplicate jobs
    for job in state["pending_analytics"]:
        if job["video_id"] == video_id:
            return

    state["pending_analytics"].append({
        "channel": channel,
        "video_id": video_id,
        "check_after": int(time.time()) + (3 * 60 * 60)
    })

    save_state(state)

    print("📊 Analytics check scheduled")


# ---------- PROCESS JOBS ----------
def run_pending_checks():

    state = load_state()

    jobs = state.get("pending_analytics", [])

    if not jobs:
        return

    remaining = []
    now = int(time.time())

    for job in jobs:

        if now < job["check_after"]:
            remaining.append(job)
            continue

        channel = job["channel"]
        video_id = job["video_id"]

        try:
            views = fetch_views(channel, video_id)

            print(f"📈 Views ({video_id}) → {views}")

            hour = str(int(time.strftime("%H")))

            append_stat(state, channel, hour, views)

        except Exception as e:
            print("Analytics fetch failed:", e)
            remaining.append(job)

    state["pending_analytics"] = remaining

    save_state(state)