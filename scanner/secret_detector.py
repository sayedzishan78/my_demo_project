
import re


SECRET_PATTERNS = {
    "AWS Access Key": (
        r"\bAKIA[0-9A-Z]{16}\b",
        "High"
    ),
    "API Key": (
        r"""(?i)\bapi[_-]?key\s*[:=]\s*["']?[A-Za-z0-9_\-]{16,}""",
        "High"
    ),
    "Access Token": (
        r"""(?i)\b(access[_-]?token|auth[_-]?token)\s*[:=]\s*["']?[A-Za-z0-9_\-\.]{16,}""",
        "High"
    ),
    "Password": (
        r"""(?i)\bpassword\s*[:=]\s*["'][^"']{8,}["']""",
        "Medium"
    ),
}


def mask_secret(value):
    """Hide detected secret values in reports."""

    if len(value) <= 8:
        return "********"

    return value[:4] + "********"


def detect_secrets(file_contents, file_path):
    """
    Detect possible exposed secrets in file content.

    file_contents: Text content of a repository file.
    file_path: Repository file name.
    """

    findings = []

    for line_number, line in enumerate(
        file_contents.splitlines(), start=1
    ):

        for secret_type, details in SECRET_PATTERNS.items():

            pattern, severity = details

            matches = re.finditer(pattern, line)

            for match in matches:

                findings.append({
                    "file": file_path,
                    "issue": f"Possible {secret_type} detected",
                    "severity": severity,
                    "line": line_number,
                    "evidence": mask_secret(match.group())
                })

    return findings
