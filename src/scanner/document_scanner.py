

import zipfile
import hashlib
import json
from pathlib import Path
from datetime import datetime


SUPPORTED_EXTENSIONS = {".docx", ".docm"}

SUSPICIOUS_INDICATORS = {
    "vba_project": "word/vbaproject.bin",
    "custom_ui": "word/customui/",
    "ole_objects": "word/embeddings/",
    "activex": "word/activex/",
}


def calculate_sha256(file_path):
    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


def scan_document(file_path):
    file_path = Path(file_path)

    result = {
        "filename": file_path.name,
        "extension": file_path.suffix.lower(),
        "scan_time": datetime.now().isoformat(),
        "sha256": None,
        "status": "NOT_SCANNED",
        "indicators": [],
        "external_relationships": [],
        "errors": []
    }

    if not file_path.is_file():
        result["errors"].append("File does not exist.")
        result["status"] = "ERROR"
        return result

    if file_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
        result["errors"].append("Unsupported file extension.")
        result["status"] = "UNSUPPORTED"
        return result

    result["sha256"] = calculate_sha256(file_path)

    if not zipfile.is_zipfile(file_path):
        result["errors"].append("Invalid ZIP-based Office document.")
        result["status"] = "INVALID"
        return result

    try:
        with zipfile.ZipFile(file_path, "r") as archive:
            names = [item.filename for item in archive.infolist()]

            if len(names) != len(set(names)):
                result["errors"].append("Duplicate ZIP entries detected.")

            bad_file = archive.testzip()

            if bad_file:
                result["errors"].append(
                    f"Corrupt ZIP component: {bad_file}"
                )

            for indicator, pattern in SUSPICIOUS_INDICATORS.items():
                if pattern.endswith("/"):
                    matches = [
                        name for name in names
                        if name.lower().startswith(pattern)
                    ]
                else:
                    matches = [
                        name for name in names
                        if name.lower() == pattern
                    ]

                if matches:
                    result["indicators"].append({
                        "type": indicator,
                        "severity": "REVIEW",
                        "files": matches
                    })

            for name in names:
                if name.lower().endswith(".rels"):
                    try:
                        relationship_data = archive.read(name)

                        if b"TargetMode=\"External\"" in relationship_data:
                            result["external_relationships"].append(name)

                    except Exception as error:
                        result["errors"].append(
                            f"Could not inspect {name}: {error}"
                        )

            if "word/document.xml" not in names:
                result["errors"].append(
                    "Main Word document XML is missing."
                )

            if result["errors"]:
                result["status"] = "REVIEW_REQUIRED"
            elif result["indicators"] or result["external_relationships"]:
                result["status"] = "SUSPICIOUS_INDICATORS_FOUND"
            else:
                result["status"] = "NO_INDICATORS_FOUND"

    except (zipfile.BadZipFile, OSError, RuntimeError) as error:
        result["errors"].append(str(error))
        result["status"] = "ERROR"

    return result


if __name__ == "__main__":
    print("=" * 55)
    print("             DOCSHIELD DOCUMENT SCANNER")
    print("=" * 55)

    target = input("\nEnter DOCX/DOCM file path: ").strip().strip('"')

    report = scan_document(target)

    print("\nSCAN RESULTS")
    print(json.dumps(report, indent=4))

    output_folder = Path("output")
    output_folder.mkdir(exist_ok=True)

    report_file = output_folder / "scan_report.json"

    report_file.write_text(
        json.dumps(report, indent=4),
        encoding="utf-8"
    )

    print(f"\nReport saved to: {report_file.resolve()}")

