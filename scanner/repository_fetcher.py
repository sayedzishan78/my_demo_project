
import requests
import base64

from scanner.github_api import (
    GitHubRateLimitError,
    github_headers,
    raise_for_github_error
)

GITLAB_API_URL = "https://gitlab.com/api/v4"
GITHUB_API_URL = "https://api.github.com"

MAX_FILE_SIZE = 500_000  # 500 KB


def fetch_gitlab_files(project_id):
    """
    Fetch file paths and text contents from a public GitLab repository.
    """

    file_paths = []
    file_contents = {}

    page = 1

    while True:

        url = f"{GITLAB_API_URL}/projects/{project_id}/repository/tree"

        params = {
            "recursive": True,
            "per_page": 100,
            "page": page
        }

        response = requests.get(
            url,
            params=params,
            timeout=20
        )

        response.raise_for_status()

        items = response.json()

        if not items:
            break

        for item in items:

            if item["type"] != "blob":
                continue

            path = item["path"]
            file_paths.append(path)

            try:

                if item.get("size", 0) > MAX_FILE_SIZE:
                    continue

                file_url = (
                    f"{GITLAB_API_URL}/projects/"
                    f"{project_id}/repository/files/"
                    f"{requests.utils.quote(path, safe='')}"
                )

                file_response = requests.get(
                    file_url,
                    params={"ref": "HEAD"},
                    timeout=20
                )

                file_response.raise_for_status()

                data = file_response.json()

                content = base64.b64decode(
                    data["content"]
                ).decode("utf-8")

                file_contents[path] = content

            except (ValueError, UnicodeDecodeError, KeyError):
                continue

        if len(items) < 100:
            break

        page += 1

    return file_paths, file_contents


def fetch_github_files(owner, repo, branch="HEAD"):
    """
    Fetch file paths and text contents from a public GitHub repository.
    """

    file_paths = []
    file_contents = {}

    url = (
        f"{GITHUB_API_URL}/repos/"
        f"{owner}/{repo}/git/trees/{branch}"
    )

    headers = github_headers()

    response = requests.get(
        url,
        headers=headers,
        params={"recursive": 1},
        timeout=20
    )

    raise_for_github_error(response)

    tree = response.json()

    if tree.get("truncated"):
        raise ValueError(
            "Repository tree is too large; complete scan is not possible"
        )

    for item in tree.get("tree", []):

        if item["type"] != "blob":
            continue

        path = item["path"]
        file_paths.append(path)

        if item.get("size", 0) > MAX_FILE_SIZE:
            continue

        try:

            file_url = (
                f"{GITHUB_API_URL}/repos/"
                f"{owner}/{repo}/contents/{requests.utils.quote(path, safe='/')}"
            )

            file_response = requests.get(
                file_url,
                headers=headers,
                params={"ref": branch},
                timeout=20
            )

            raise_for_github_error(file_response)

            data = file_response.json()

            if data.get("encoding") != "base64":
                continue

            content = base64.b64decode(
                data["content"]
            ).decode("utf-8")

            file_contents[path] = content

        except GitHubRateLimitError:
            raise
        except (ValueError, UnicodeDecodeError, KeyError):
            continue

    return file_paths, file_contents
