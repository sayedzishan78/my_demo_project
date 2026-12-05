import requests
import streamlit as st

from scanner.github_api import GitHubRateLimitError, get_github_repositories
from scanner.gitlab_api import get_group_projects, get_user_projects
from scanner.repository_fetcher import fetch_github_files, fetch_gitlab_files
from scanner.scanner import scan_repository


st.set_page_config(
    page_title="Repository Risk Scanner",
    page_icon="🔎",
    layout="wide"
)

st.title("Repository Risk Scanner")
st.caption("Scan public GitHub and GitLab repositories for common security risks.")

with st.sidebar:
    st.header("Scan setup")
    platform = st.selectbox("Platform", ["GitHub", "GitLab"])

    account_types = (
        ["User", "Organization"]
        if platform == "GitHub"
        else ["User", "Group"]
    )
    account_type = st.selectbox("Account type", account_types)
    account_name = st.text_input("Username or account name").strip()
    load_repositories = st.button(
        "Load repositories",
        type="primary",
        width="stretch"
    )

current_source = (platform, account_type, account_name)

if load_repositories:
    st.session_state.pop("repository_data", None)
    st.session_state.pop("scan_results", None)
    if not account_name:
        st.sidebar.error("Enter a username or account name.")
    else:
        try:
            with st.spinner("Loading public repositories..."):
                if platform == "GitHub":
                    repositories = get_github_repositories(
                        account_name,
                        "user" if account_type == "User" else "org"
                    )
                elif account_type == "User":
                    repositories = get_user_projects(account_name)
                else:
                    repositories = get_group_projects(account_name)

            st.session_state["repository_data"] = {
                "source": current_source,
                "repositories": repositories
            }
            st.session_state.pop("scan_results", None)
        except (requests.exceptions.RequestException, ValueError) as error:
            st.sidebar.error(str(error))

repository_data = st.session_state.get("repository_data")
if not repository_data or repository_data["source"] != current_source:
    st.info("Choose an account in the sidebar and load its repositories to begin.")
    st.stop()

repositories = repository_data["repositories"]
if not repositories:
    st.warning("No public repositories were found for this account.")
    st.stop()


def repository_label(repository):
    if platform == "GitHub":
        owner = repository.get("owner", {}).get("login", account_name)
        return repository.get("full_name", f"{owner}/{repository['name']}")

    return repository.get("path_with_namespace", repository["name"])


labels_to_repositories = {
    repository_label(repository): repository
    for repository in repositories
}

st.subheader(f"Repositories ({len(repositories)})")
selected_labels = st.multiselect(
    "Select repositories to scan",
    options=list(labels_to_repositories),
    default=[]
)

scan_clicked = st.button(
    "Scan selected repositories",
    type="primary",
    disabled=not selected_labels
)

if scan_clicked:
    scan_results = []
    progress = st.progress(0, text="Preparing scan...")

    for index, label in enumerate(selected_labels):
        repository = labels_to_repositories[label]
        try:
            if platform == "GitHub":
                owner = repository.get("owner", {}).get("login", account_name)
                file_paths, file_contents = fetch_github_files(
                    owner,
                    repository["name"],
                    repository.get("default_branch") or "HEAD"
                )
            else:
                file_paths, file_contents = fetch_gitlab_files(
                    repository["id"]
                )

            report = scan_repository(file_paths, file_contents)
            scan_results.append({
                "repository": label,
                "report": report,
                "error": None
            })
        except (
            GitHubRateLimitError,
            requests.exceptions.RequestException,
            ValueError,
            KeyError
        ) as error:
            scan_results.append({
                "repository": label,
                "report": None,
                "error": str(error)
            })

        progress.progress(
            (index + 1) / len(selected_labels),
            text=f"Scanned {index + 1} of {len(selected_labels)} repositories"
        )

    st.session_state["scan_results"] = {
        "source": current_source,
        "repositories": selected_labels,
        "results": scan_results
    }

scan_data = st.session_state.get("scan_results")
if (
    not scan_data
    or scan_data["source"] != current_source
    or scan_data["repositories"] != selected_labels
):
    if scan_data and selected_labels:
        st.info("Click **Scan selected repositories** to refresh the dashboard.")
    st.stop()

successful_scans = [
    result for result in scan_data["results"]
    if result["report"] is not None
]
errors = [
    result for result in scan_data["results"]
    if result["error"] is not None
]

total_issues = sum(
    result["report"]["total_issues"] for result in successful_scans
)
high_issues = sum(
    result["report"]["severity_summary"]["High"]
    for result in successful_scans
)
medium_issues = sum(
    result["report"]["severity_summary"]["Medium"]
    for result in successful_scans
)
low_issues = sum(
    result["report"]["severity_summary"]["Low"]
    for result in successful_scans
)

st.divider()
st.subheader("Scan overview")
metric_columns = st.columns(5)
metric_columns[0].metric("Scanned", len(successful_scans))
metric_columns[1].metric("Total issues", total_issues)
metric_columns[2].metric("High", high_issues)
metric_columns[3].metric("Medium", medium_issues)
metric_columns[4].metric("Low", low_issues)

summary_rows = [
    {
        "Repository": result["repository"],
        "Issues": result["report"]["total_issues"],
        "High": result["report"]["severity_summary"]["High"],
        "Medium": result["report"]["severity_summary"]["Medium"],
        "Low": result["report"]["severity_summary"]["Low"]
    }
    for result in successful_scans
]
if summary_rows:
    st.dataframe(summary_rows, width="stretch", hide_index=True)

if errors:
    st.subheader("Repositories that could not be scanned")
    for result in errors:
        st.error(f"{result['repository']}: {result['error']}")

if successful_scans:
    st.subheader("Findings")
    for result in successful_scans:
        report = result["report"]
        with st.expander(
            f"{result['repository']} — {report['total_issues']} issue(s)"
        ):
            if not report["all_issues"]:
                st.success("No security issues detected.")
                continue

            st.dataframe(
                [
                    {
                        "Severity": issue.get("severity", "Low"),
                        "Issue": issue.get("issue", "Unknown"),
                        "File": issue.get("file", "N/A"),
                        "Line": issue.get("line", ""),
                        "Evidence": issue.get("evidence", "")
                    }
                    for issue in report["all_issues"]
                ],
                width="stretch",
                hide_index=True
            )
