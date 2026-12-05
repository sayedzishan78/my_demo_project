
import requests

from scanner.gitlab_api import (
    get_user_projects,
    get_group_projects
)

from scanner.github_api import get_github_repositories

from scanner.repository_fetcher import (
    fetch_gitlab_files,
    fetch_github_files
)

from scanner.scanner import scan_repository


def display_scan_report(repo_name, report):

    print("\n" + "=" * 60)
    print(f"SECURITY REPORT: {repo_name}")
    print("=" * 60)

    print(f"Total Issues: {report['total_issues']}")

    print("\nSeverity Summary:")
    for severity, count in report["severity_summary"].items():
        print(f"{severity}: {count}")

    if not report["all_issues"]:
        print("\nNo security issues detected.")
        return

    print("\nDETECTED ISSUES")
    print("-" * 60)

    for issue in report["all_issues"]:
        print(f"Issue: {issue.get('issue', 'Unknown')}")
        print(f"File: {issue.get('file', 'N/A')}")
        print(f"Severity: {issue.get('severity', 'Low')}")

        if "line" in issue:
            print(f"Line: {issue['line']}")

        print("-" * 60)


def scan_repositories(repositories, platform):

    if not repositories:
        print("No public repositories found.")
        return

    print(f"\nTotal repositories found: {len(repositories)}")

    for repo in repositories:

        name = repo["name"]

        print("\n" + "#" * 60)
        print(f"Scanning: {name}")
        print("#" * 60)

        try:

            if platform == "gitlab":

                file_paths, file_contents = fetch_gitlab_files(
                    repo["id"],
                    repo["default_branch"]
                )

            else:

                owner = repo["owner"]["login"]

                file_paths, file_contents = fetch_github_files(
                    owner,
                    name,
                    repo["default_branch"]
                )

            report = scan_repository(
                file_paths,
                file_contents
            )

            display_scan_report(name, report)

        except (requests.exceptions.RequestException, ValueError, KeyError) as error:

            print(f"Could not scan {name}: {error}")


def main():

    print("=" * 60)
    print("       MULTI-PLATFORM REPOSITORY RISK SCANNER")
    print("=" * 60)

    print("\nSelect Platform:")
    print("1. GitLab")
    print("2. GitHub")

    platform_choice = input("\nEnter choice: ").strip()

    try:

        if platform_choice == "1":

            platform = "gitlab"

            print("\nSelect Account Type:")
            print("1. User")
            print("2. Group")

            account_choice = input("Enter choice: ").strip()

            username = input(
                "Enter GitLab username or group name: "
            ).strip()

            if account_choice == "1":
                repositories = get_user_projects(username)

            elif account_choice == "2":
                repositories = get_group_projects(username)

            else:
                print("Invalid account type.")
                return

        elif platform_choice == "2":

            platform = "github"

            print("\nSelect Account Type:")
            print("1. User")
            print("2. Organization")

            account_choice = input("Enter choice: ").strip()

            username = input(
                "Enter GitHub username or organization: "
            ).strip()

            if account_choice == "1":
                repositories = get_github_repositories(
                    username,
                    "user"
                )

            elif account_choice == "2":
                repositories = get_github_repositories(
                    username,
                    "org"
                )

            else:
                print("Invalid account type.")
                return

        else:
            print("Invalid platform choice.")
            return

        scan_repositories(repositories, platform)

    except ValueError as error:
        print(f"\nError: {error}")

    except requests.exceptions.RequestException as error:
        print(f"\nNetwork/API error: {error}")


if __name__ == "__main__":
    main()
