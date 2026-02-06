from livekit.api import AccessToken, VideoGrants
import os
from dotenv import load_dotenv

load_dotenv()

LIVEKIT_API = os.getenv("LIVEKIT_API")
LIVEKIT_API_SECRET = os.getenv("LIVEKIT_API_SECRET")

ROOM_NAME = "test"

token = (
    AccessToken(
        api_key=LIVEKIT_API,
        api_secret=LIVEKIT_API_SECRET,
    )
    .with_identity("insurance-rep")
    .with_grants(
        VideoGrants(
            room_join=True,
            room=ROOM_NAME
        )
    )
    .to_jwt()
)

print(token)
