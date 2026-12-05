
from scanner.gitlab_api import get_user_projects


def main():
    print("=" * 50)
    print("       GITLAB PUBLIC REPOSITORY SCANNER")
    print("=" * 50)

    username = input("Enter GitLab username: ")

    try:
        projects = get_user_projects(username)

        print(f"\nTotal repositories found: {len(projects)}")

        if not projects:
            print("No public repositories found.")
            return

        print("\nREPOSITORY DETAILS")
        print("-" * 50)

        for project in projects:
            print(f"Name: {project['name']}")
            print(f"URL: {project['web_url']}")
            print(f"Description: {project.get('description') or 'No description'}")
            print("-" * 50)

    except ValueError as error:
        print(f"Error: {error}")

    except requests.exceptions.RequestException as error:
        print(f"Network/API error: {error}")


if __name__ == "__main__":
    import requests
    main()
