
import json
from pathlib import Path
from datetime import datetime

from src.scanner.document_scanner import scan_document
from src.analyzer.document_analyzer import analyze_document


def generate_report(file_path):
    file_path = Path(file_path)

    report = {
        "tool": "DocShield",
        "version": "0.1.0",
        "report_time": datetime.now().isoformat(),
        "filename": file_path.name,
        "scanner_results": {},
        "analyzer_results": {},
        "assessment": "NOT_ASSESSED"
    }

    # Run the structural scanner
    scanner_result = scan_document(file_path)
    report["scanner_results"] = scanner_result

    # Run the deeper document analyzer
    analyzer_result = analyze_document(file_path)
    report["analyzer_results"] = analyzer_result

    # Combine findings for a preliminary assessment
    indicators_found = (
        scanner_result.get("indicators", [])
        or scanner_result.get("external_relationships", [])
        or analyzer_result.get("macro_references", [])
        or analyzer_result.get("embedded_objects", [])
        or analyzer_result.get("activex_components", [])
        or analyzer_result.get("external_relationships", [])
        or analyzer_result.get("suspicious_xml_patterns", [])
    )

    errors_found = (
        scanner_result.get("errors", [])
        or analyzer_result.get("errors", [])
    )

    if errors_found:
        report["assessment"] = "REVIEW_REQUIRED"
    elif indicators_found:
        report["assessment"] = "SUSPICIOUS_INDICATORS_FOUND"
    elif scanner_result.get("status") == "NO_INDICATORS_FOUND":
        report["assessment"] = "NO_INDICATORS_FOUND"
    else:
        report["assessment"] = "REVIEW_REQUIRED"

    return report


def save_report(report, output_folder="output"):
    output_path = Path(output_folder)
    output_path.mkdir(parents=True, exist_ok=True)

    filename = Path(report["filename"]).stem
    report_file = output_path / f"{filename}_report.json"

    report_file.write_text(
        json.dumps(report, indent=4),
        encoding="utf-8"
    )

    return report_file


if __name__ == "__main__":
    target = input("Enter DOCX/DOCM file path: ").strip().strip('"')

    result = generate_report(target)
    saved_file = save_report(result)

    print("\n" + "=" * 55)
    print("             DOCSHIELD SECURITY REPORT")
    print("=" * 55)

    print(json.dumps(result, indent=4))
    print(f"\nReport saved to: {saved_file.resolve()}")
