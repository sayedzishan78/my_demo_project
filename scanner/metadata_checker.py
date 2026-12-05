
def check_metadata(file_paths):

    file_names = {
        path.replace("\\", "/").split("/")[-1].lower()
        for path in file_paths
    }

    findings = []

    # Check README
    if not any(name.startswith("readme") for name in file_names):

        findings.append({
            "issue": "README file missing",
            "severity": "Low"
        })

    # Check LICENSE
    if not any(
        name.startswith("license") or name.startswith("licence")
        for name in file_names
    ):

        findings.append({
            "issue": "LICENSE file missing",
            "severity": "Low"
        })

    return findings
