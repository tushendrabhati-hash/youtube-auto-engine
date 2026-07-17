MAX_SAMPLES_PER_HOUR = 20


def append_stat(state, channel, hour, value, max_samples=MAX_SAMPLES_PER_HOUR):
    """Append a value to state["upload_stats"][channel][hour], capping history."""

    state.setdefault("upload_stats", {})
    state["upload_stats"].setdefault(channel, {})
    state["upload_stats"][channel].setdefault(str(hour), [])

    bucket = state["upload_stats"][channel][str(hour)]

    bucket.append(value)

    # prevent infinite growth
    if len(bucket) > max_samples:
        bucket.pop(0)

    return bucket
