
import zipfile
import re
from pathlib import Path
from lxml import etree


def analyze_document(file_path):
    file_path = Path(file_path)

    analysis = {
        "filename": file_path.name,
        "macro_references": [],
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

            # 1. Inspect VBA project references
            for name in names:
                if name.lower() == "word/vbaproject.bin":
                    analysis["macro_references"].append(name)

            # 2. Inspect embedded OLE objects
            for name in names:
                if name.lower().startswith("word/embeddings/"):
                    analysis["embedded_objects"].append(name)

            # 3. Inspect ActiveX components
            for name in names:
                if name.lower().startswith("word/activex/"):
                    analysis["activex_components"].append(name)

            # 4. Inspect external relationships
            for name in names:
                if name.lower().endswith(".rels"):
                    try:
                        xml_data = archive.read(name)
                        root = etree.fromstring(xml_data)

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

            # 5. Inspect selected potentially risky XML patterns
            suspicious_patterns = {
                "DDE/DDEAUTO field instruction":
                    rb"\b(?:DDEAUTO|DDE)\b",
                "External template reference":
                    rb"attachedTemplate",
                "Word field instruction":
                    rb"<w:instrText"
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

