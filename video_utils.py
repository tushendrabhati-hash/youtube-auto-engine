import os


def find_input_video(job_folder):
    """Return the path to the downloaded source video (001_*.mp4) or None."""

    for f in os.listdir(job_folder):
        if f.startswith("001_") and f.endswith(".mp4"):
            return os.path.join(job_folder, f)

    return None
