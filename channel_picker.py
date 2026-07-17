import random

from channels import load_upload_channels


def get_random_channel():
    return random.choice(load_upload_channels())
