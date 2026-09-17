from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request

TOKEN_DIR = "tokens"

READONLY_SCOPES = [
    "https://www.googleapis.com/auth/youtube.readonly"
]


def get_youtube(channel, scopes=None):

    if scopes is None:
        scopes = READONLY_SCOPES

    token_path = f"{TOKEN_DIR}/{channel}.json"

    creds = Credentials.from_authorized_user_file(
        token_path,
        scopes
    )

    # auto refresh token
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())

        with open(token_path, "w") as f:
            f.write(creds.to_json())

    return build("youtube", "v3", credentials=creds)
