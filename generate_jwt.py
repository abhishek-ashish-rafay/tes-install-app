import time
import jwt
import requests
from git import Repo


APP_ID = "YOUR_APP_ID"
INSTALLATION_ID = "YOUR_INSTALLATION_ID"
PRIVATE_KEY_PATH = "tes-app-key.pem"

REPO_URL = "your-repo-url"  
CLONE_PATH = "./tes-install-app"


def generate_jwt():
    with open(PRIVATE_KEY_PATH, "r") as f:
        private_key = f.read()

    now = int(time.time())

    payload = {
        "iat": now - 60,
        "exp": now + 600,
        "iss": APP_ID,
    }

    return jwt.encode(
        payload,
        private_key,
        algorithm="RS256",
    )


def get_installation_token():
    jwt_token = generate_jwt()

    headers = {
        "Authorization": f"Bearer {jwt_token}",
        "Accept": "application/vnd.github+json",
    }

    response = requests.post(
        f"https://api.github.com/app/installations/{INSTALLATION_ID}/access_tokens",
        headers=headers,
    )

    response.raise_for_status()

    return response.json()["token"]


def get_authenticated_repo_url(repo_url, token):
    return repo_url.replace(
        "https://github.com/",
        f"https://x-access-token:{token}@github.com/",
    )


def clone_repo():
    token = get_installation_token()

    auth_url = get_authenticated_repo_url(
        REPO_URL,
        token,
    )

    Repo.clone_from(
        auth_url,
        CLONE_PATH,
    )

    print("Clone successful")


if __name__ == "__main__":
    clone_repo()