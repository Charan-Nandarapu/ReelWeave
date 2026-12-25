from pathlib import Path
from google_auth_oauthlib.flow import InstalledAppFlow

ROOT = Path(__file__).resolve().parents[2]

CLIENT_FILE = ROOT / "credentials/youtube-oauth-client.json"
TOKEN_FILE = ROOT / "credentials/youtube-token.json"

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.readonly",
]

def authenticate_youtube():
    flow = InstalledAppFlow.from_client_secrets_file(
        str(CLIENT_FILE),
        scopes=SCOPES,
    )

    credentials = flow.run_local_server(
        host="localhost",
        port=0,
        access_type="offline",
        prompt="consent",
    )

    TOKEN_FILE.write_text(credentials.to_json(), encoding="utf-8")
    TOKEN_FILE.chmod(0o600)

    print("\nYouTube OAuth authentication successful!")
    print("Token saved securely.")
    print("No video has been uploaded.")

if __name__ == "__main__":
    authenticate_youtube()
