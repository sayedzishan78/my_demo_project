
import re


SENSITIVE_FILE_PATTERNS = [
    r"(^|/)\.env($|\.)",
    r"(^|/).*\.pem$",
    r"(^|/)id_rsa$",
    r"(^|/)id_ed25519$",
    r"(^|/)secrets\.yml$",
    r"(^|/)secrets\.yaml$",
    r"(^|/)config\.json$",
    r"(^|/)credentials\.json$",
]


def check_sensitive_files(file_paths):
    """
    Check repository file paths for sensitive filenames.
    """

    detected_files = []

    for file_path in file_paths:

        normalized_path = file_path.replace("\\", "/")

        for pattern in SENSITIVE_FILE_PATTERNS:

            if re.search(pattern, normalized_path, re.IGNORECASE):

                detected_files.append({
                    "file": normalized_path,
                    "issue": "Sensitive file detected",
                    "severity": "High"
                })

                break

    return detected_files
