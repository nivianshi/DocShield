
import zipfile
import re
from pathlib import Path
from lxml import etree
from oletools.olevba import VBA_Parser


def analyze_document(file_path):
    file_path = Path(file_path)

    analysis = {
        "filename": file_path.name,
        "macro_references": [],
        "macro_analysis": [],
        "suspicious_macro_keywords": [],
        "auto_execution_indicators": [],
        "embedded_objects": [],
        "activex_components": [],
        "external_relationships": [],
        "suspicious_xml_patterns": [],
        "errors": []
    }

    if not file_path.is_file():
        analysis["errors"].append("File does not exist.")
        return analysis

    if file_path.suffix.lower() not in {".docx", ".docm"}:
        analysis["errors"].append("Unsupported file extension.")
        return analysis

    if not zipfile.is_zipfile(file_path):
        analysis["errors"].append("Invalid ZIP-based Office document.")
        return analysis

    try:
        with zipfile.ZipFile(file_path, "r") as archive:
            names = archive.namelist()

            for name in names:
                lower_name = name.lower()

                if lower_name == "word/vbaproject.bin":
                    analysis["macro_references"].append(name)

                if lower_name.startswith("word/embeddings/"):
                    analysis["embedded_objects"].append(name)

                if lower_name.startswith("word/activex/"):
                    analysis["activex_components"].append(name)

                if lower_name.endswith(".rels"):
                    try:
                        root = etree.fromstring(archive.read(name))

                        for relationship in root:
                            if relationship.get("TargetMode") == "External":
                                analysis["external_relationships"].append({
                                    "source": name,
                                    "target": relationship.get("Target"),
                                    "type": relationship.get("Type")
                                })

                    except Exception as error:
                        analysis["errors"].append(
                            f"Relationship parsing error in {name}: {error}"
                        )

            suspicious_patterns = {
                "DDE/DDEAUTO field instruction": rb"\b(?:DDEAUTO|DDE)\b",
                "External template reference": rb"attachedTemplate",
                "Word field instruction": rb"<w:instrText"
            }

            for name in names:
                if name.lower().endswith(".xml"):
                    try:
                        content = archive.read(name)

                        for description, pattern in suspicious_patterns.items():
                            if re.search(pattern, content, re.IGNORECASE):
                                analysis["suspicious_xml_patterns"].append({
                                    "file": name,
                                    "pattern": description
                                })

                    except Exception as error:
                        analysis["errors"].append(
                            f"XML inspection error in {name}: {error}"
                        )

    except (zipfile.BadZipFile, OSError, RuntimeError) as error:
        analysis["errors"].append(str(error))
        return analysis

    # Inspect VBA macros without executing them.
    if analysis["macro_references"]:
        parser = None

        try:
            parser = VBA_Parser(str(file_path))

            if parser.detect_vba_macros():
                for filename, stream_path, vba_filename, vba_code in parser.extract_macros():
                    macro_entry = {
                        "filename": filename,
                        "stream": stream_path,
                        "module": vba_filename,
                        "code_length": len(vba_code)
                    }

                    analysis["macro_analysis"].append(macro_entry)

                results = parser.analyze_macros()

                for keyword_type, keyword, description in results:
                    finding = {
                        "type": keyword_type,
                        "keyword": keyword,
                        "description": description
                    }

                    if finding not in analysis["suspicious_macro_keywords"]:
                        analysis["suspicious_macro_keywords"].append(finding)

                    if keyword_type == "AutoExec":
                        if finding not in analysis["auto_execution_indicators"]:
                            analysis["auto_execution_indicators"].append(finding)

        except Exception as error:
            analysis["errors"].append(
                f"VBA analysis error: {error}"
            )

        finally:
            if parser is not None:
                try:
                    parser.close()
                except Exception:
                    pass

    return analysis

