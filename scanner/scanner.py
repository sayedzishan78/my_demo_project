
from scanner.sensitive_files import check_sensitive_files
from scanner.secret_detector import detect_secrets
from scanner.metadata_checker import check_metadata


def scan_repository(file_paths, file_contents):
    """
    Run all security checks on one repository.

    file_paths: List of repository file paths.
    file_contents: Dictionary containing file paths and text contents.
    """

    results = {
        "sensitive_files": [],
        "exposed_secrets": [],
        "metadata_issues": []
    }

    # 1. Sensitive file detection
    results["sensitive_files"] = check_sensitive_files(file_paths)

    # 2. Secret detection
    for file_path, content in file_contents.items():

        findings = detect_secrets(content, file_path)

        results["exposed_secrets"].extend(findings)

    # 3. Metadata checking
    results["metadata_issues"] = check_metadata(file_paths)

    # Combine all findings
    all_issues = (
        results["sensitive_files"]
        + results["exposed_secrets"]
        + results["metadata_issues"]
    )

    # Calculate severity summary
    severity_summary = {
        "High": 0,
        "Medium": 0,
        "Low": 0
    }

    for issue in all_issues:

        severity = issue.get("severity", "Low")

        if severity in severity_summary:
            severity_summary[severity] += 1

    return {
        "results": results,
        "total_issues": len(all_issues),
        "severity_summary": severity_summary,
        "all_issues": all_issues
    }
