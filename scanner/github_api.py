
import os
import requests
from datetime import datetime, timezone
from urllib.parse import quote

GITHUB_API_URL = "https://api.github.com"


class GitHubRateLimitError(ValueError):
    pass


def github_headers():
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28"
    }

    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if token:
        headers["Authorization"] = f"Bearer {token}"

    return headers


def raise_for_github_error(response):
    if response.status_code == 403:
        try:
            message = response.json().get("message", "")
        except ValueError:
            message = ""

        remaining = response.headers.get("X-RateLimit-Remaining")
        if remaining == "0" or "rate limit" in message.lower():
            reset = response.headers.get("X-RateLimit-Reset")
            reset_message = ""
            if reset and reset.isdigit():
                reset_time = datetime.fromtimestamp(
                    int(reset), timezone.utc
                ).strftime("%Y-%m-%d %H:%M:%S UTC")
                reset_message = f" Limit resets at {reset_time}."

            raise GitHubRateLimitError(
                "GitHub API rate limit exceeded. Set the GITHUB_TOKEN "
                "environment variable to a GitHub token, or wait for the "
                f"limit to reset.{reset_message}"
            )

    response.raise_for_status()


def get_github_repositories(account_name, account_type="user"):

    account_name = account_name.strip()

    if not account_name:
        raise ValueError("GitHub username cannot be empty")

    account_type = account_type.strip().lower()

    if account_type not in ("user", "org"):
        raise ValueError("Account type must be user or org")

    safe_name = quote(account_name, safe="")

    if account_type == "user":
        url = f"{GITHUB_API_URL}/users/{safe_name}/repos"
    else:
        url = f"{GITHUB_API_URL}/orgs/{safe_name}/repos"

    repositories = []
    page = 1

    while True:

        params = {
            "type": "public",
            "per_page": 100,
            "page": page
        }

        response = requests.get(
            url,
            params=params,
            headers=github_headers(),
            timeout=15
        )

        if response.status_code == 404:
            raise ValueError("GitHub account not found or unavailable")

        raise_for_github_error(response)

        page_repositories = response.json()

        if not page_repositories:
            break

        repositories.extend(page_repositories)

        if len(page_repositories) < 100:
            break

        page += 1

    return repositories
