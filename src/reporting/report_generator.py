
import json
from pathlib import Path
from datetime import datetime

from src.scanner.document_scanner import scan_document
from src.analyzer.document_analyzer import analyze_document


def generate_report(file_path):
    file_path = Path(file_path)

    report = {
        "tool": "DocShield",
        "version": "0.2.0",
        "report_time": datetime.now().isoformat(),
        "filename": file_path.name,
        "scanner_results": {},
        "analyzer_results": {},
        "assessment": "NOT_ASSESSED"
    }

    scanner_result = scan_document(file_path)
    analyzer_result = analyze_document(file_path)

    report["scanner_results"] = scanner_result
    report["analyzer_results"] = analyzer_result

    indicators_found = any([
        scanner_result.get("indicators"),
        scanner_result.get("external_relationships"),
        analyzer_result.get("macro_references"),
        analyzer_result.get("macro_analysis"),
        analyzer_result.get("suspicious_macro_keywords"),
        analyzer_result.get("auto_execution_indicators"),
        analyzer_result.get("embedded_objects"),
        analyzer_result.get("activex_components"),
        analyzer_result.get("external_relationships"),
        analyzer_result.get("suspicious_xml_patterns")
    ])

    errors_found = bool(
        scanner_result.get("errors")
        or analyzer_result.get("errors")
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
