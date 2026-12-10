
import zipfile
from pathlib import Path
from lxml import etree


CONTENT_TYPES_NS = (
    "http://schemas.openxmlformats.org/package/2006/content-types"
)

RELATIONSHIPS_NS = (
    "http://schemas.openxmlformats.org/package/2006/relationships"
)

XML_PARSER = etree.XMLParser(
    resolve_entities=False,
    no_network=True,
    load_dtd=False,
    recover=False,
    huge_tree=False
)


def validate_document(file_path):
    file_path = Path(file_path)

    result = {
        "filename": file_path.name,
        "valid_zip": False,
        "crc_check": False,
        "main_document_present": False,
        "content_types_valid": False,
        "xml_files_valid": [],
        "relationship_files_valid": [],
        "missing_relationship_targets": [],
        "errors": [],
        "warnings": [],
        "status": "NOT_VALIDATED"
    }

    if not file_path.is_file():
        result["errors"].append("File does not exist.")
        result["status"] = "VALIDATION_FAILED"
        return result

    if file_path.suffix.lower() not in {".docx", ".docm"}:
        result["errors"].append("Unsupported file extension.")
        result["status"] = "VALIDATION_FAILED"
        return result

    if not zipfile.is_zipfile(file_path):
        result["errors"].append("File is not a valid ZIP-based Office package.")
        result["status"] = "VALIDATION_FAILED"
        return result

    try:
        with zipfile.ZipFile(file_path, "r") as archive:
            names = archive.namelist()
            name_set = set(names)

            result["valid_zip"] = True

            if len(names) != len(name_set):
                result["errors"].append(
                    "Duplicate entries found in the ZIP archive."
                )

            bad_file = archive.testzip()

            if bad_file is None:
                result["crc_check"] = True
            else:
                result["errors"].append(
                    f"CRC check failed for: {bad_file}"
                )

            if "word/document.xml" in name_set:
                result["main_document_present"] = True
            else:
                result["errors"].append(
                    "Main Word document part is missing."
                )

            # Validate [Content_Types].xml
            if "[Content_Types].xml" in name_set:
                try:
                    content_root = etree.fromstring(
                        archive.read("[Content_Types].xml"),
                        parser=XML_PARSER
                    )

                    if content_root.tag == (
                        f"{{{CONTENT_TYPES_NS}}}Types"
                    ):
                        result["content_types_valid"] = True
                    else:
                        result["errors"].append(
                            "Invalid content types root element."
                        )

                except (etree.XMLSyntaxError, ValueError) as error:
                    result["errors"].append(
                        f"Content types XML error: {error}"
                    )
            else:
                result["errors"].append(
                    "[Content_Types].xml is missing."
                )

            # Validate XML and relationship files
            for name in names:
                if not name.lower().endswith(".xml") and not name.lower().endswith(".rels"):
                    continue

                try:
                    root = etree.fromstring(
                        archive.read(name),
                        parser=XML_PARSER
                    )

                    if name.lower().endswith(".rels"):
                        if root.tag != f"{{{RELATIONSHIPS_NS}}}Relationships":
                            result["errors"].append(
                                f"Invalid relationship root in {name}."
                            )
                        else:
                            result["relationship_files_valid"].append(name)

                            for relationship in root:
                                target = relationship.get("Target")
                                mode = relationship.get("TargetMode")

                                if not target or mode == "External":
                                    continue

                                # Resolve relationship target relative to
                                # the source part's directory.
                                if name == "_rels/.rels":
                                  source_dir = ""
                                else:
                                  source_dir = name.rsplit("/", 1)[0].removesuffix("/_rels")

                                if target.startswith("/"):
                                    resolved = target.lstrip("/")
                                else:
                                    resolved = (
                                        f"{source_dir}/{target}"
                                        if source_dir else target
                                    )

                                parts = []

                                for part in resolved.split("/"):
                                    if part in ("", "."):
                                        continue
                                    if part == "..":
                                        if parts:
                                            parts.pop()
                                    else:
                                        parts.append(part)

                                resolved = "/".join(parts)

                                if resolved not in name_set:
                                    result["missing_relationship_targets"].append({
                                        "relationship_file": name,
                                        "target": target,
                                        "resolved_target": resolved
                                    })

                    else:
                        result["xml_files_valid"].append(name)

                except (etree.XMLSyntaxError, ValueError) as error:
                    result["errors"].append(
                        f"XML parsing error in {name}: {error}"
                    )

            if result["missing_relationship_targets"]:
                result["errors"].append(
                    "One or more internal relationship targets are missing."
                )

    except (zipfile.BadZipFile, OSError, RuntimeError) as error:
        result["errors"].append(str(error))

    if result["errors"]:
        result["status"] = "VALIDATION_FAILED"

    elif result["warnings"]:
        result["status"] = "REVIEW_REQUIRED"

    else:
        result["status"] = "STRUCTURALLY_VALID"

    return result
