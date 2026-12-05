
import requests
from urllib.parse import quote


# GitLab API base URL
GITLAB_API_URL = "https://gitlab.com/api/v4"


def get_user_projects(username):
    """
    Fetch all public projects of a GitLab user.
    """

    username = username.strip()

    if not username:
        raise ValueError("GitLab username cannot be empty")

    safe_username = quote(username, safe="")

    url = f"{GITLAB_API_URL}/users/{safe_username}/projects"

    projects = []
    page = 1

    while True:

        params = {
            "visibility": "public",
            "per_page": 100,
            "page": page
        }

        response = requests.get(
            url,
            params=params,
            timeout=15
        )

        if response.status_code == 404:
            raise ValueError(
                "GitLab user not found or unavailable"
            )

        response.raise_for_status()

        page_projects = response.json()

        if not page_projects:
            break

        projects.extend(page_projects)

        if len(page_projects) < 100:
            break

        page += 1

    return projects


def get_group_projects(group_name):
    """
    Fetch all public projects of a GitLab group.
    """

    group_name = group_name.strip()

    if not group_name:
        raise ValueError("GitLab group name cannot be empty")

    safe_group = quote(group_name, safe="")

    url = f"{GITLAB_API_URL}/groups/{safe_group}/projects"

    projects = []
    page = 1

    while True:

        params = {
            "visibility": "public",
            "per_page": 100,
            "page": page
        }

        response = requests.get(
            url,
            params=params,
            timeout=15
        )

        if response.status_code == 404:
            raise ValueError(
                "GitLab group not found or unavailable"
            )

        response.raise_for_status()

        page_projects = response.json()

        if not page_projects:
            break

        projects.extend(page_projects)

        if len(page_projects) < 100:
            break

        page += 1

    return projects
