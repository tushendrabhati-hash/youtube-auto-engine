from auto_recovery import safe_run
from youtube_client import get_youtube


def fetch_views(channel, video_id):

    youtube = get_youtube(channel)

    def api_call():
        return youtube.videos().list(
            part="statistics",
            id=video_id
        ).execute()

    response = safe_run("analytics_fetch", api_call)

    items = response.get("items", [])

    if not items:
        return 0

    return int(items[0]["statistics"].get("viewCount", 0))
