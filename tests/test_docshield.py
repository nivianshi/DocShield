
import zipfile

from src.scanner.document_scanner import scan_document
from src.analyzer.document_analyzer import analyze_document


def create_test_docx(path):
    """Create a harmless minimal ZIP-based Word test fixture."""
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr(
            "word/document.xml",
            '<?xml version="1.0"?>'
            '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
            '<w:body><w:p><w:r><w:t>Harmless test document</w:t>'
            '</w:r></w:p></w:body></w:document>'
        )


def test_clean_document_has_no_indicators(tmp_path):
    test_file = tmp_path / "clean_test.docx"
    create_test_docx(test_file)

    result = scan_document(test_file)

    assert result["status"] == "NO_INDICATORS_FOUND"
    assert result["indicators"] == []
    assert result["errors"] == []


def test_vba_project_reference_is_detected(tmp_path):
    test_file = tmp_path / "synthetic_macro.docm"

    with zipfile.ZipFile(test_file, "w") as archive:
        archive.writestr("word/document.xml", "<document/>")
        archive.writestr(
            "word/vbaProject.bin",
            b"DOCSHIELD_HARMLESS_TEST_MARKER"
        )

    result = analyze_document(test_file)

    assert "word/vbaProject.bin" in result["macro_references"]


def test_invalid_document_is_handled(tmp_path):
    test_file = tmp_path / "invalid.docx"
    test_file.write_text("This is not a valid Word document.")

    result = scan_document(test_file)

    assert result["status"] != "NO_INDICATORS_FOUND"
    assert result["errors"]

