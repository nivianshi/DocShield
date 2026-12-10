# 🛡️ DocShield

**A Python-based security tool for inspecting and validating Microsoft Word documents (.docx and .docm).**

DocShield is an ongoing cybersecurity project focused on identifying potentially suspicious components within Microsoft Word documents, analyzing VBA macros, validating document package integrity, and generating structured security reports.

The project is inspired by practical document security challenges and aims to make Word document inspection more accessible to security analysts.

## 🎯 Project Objectives

- Inspect the internal structure of Word documents.
- Identify macro-related components and suspicious VBA indicators.
- Detect embedded OLE objects and ActiveX components.
- Inspect external document relationships.
- Identify potentially suspicious XML patterns.
- Validate ZIP integrity, XML structure, and internal document relationships.
- Generate structured JSON security reports.
- Develop safe document sanitization capabilities.

## ✨ Current Features

| Feature | Status |
|---|---|
| DOCX/DOCM structural scanning | Implemented |
| SHA-256 file hashing | Implemented |
| VBA project reference detection | Implemented |
| Embedded OLE object detection | Implemented |
| ActiveX component detection | Implemented |
| External relationship inspection | Implemented |
| Basic XML pattern inspection | Implemented |
| VBA macro analysis using oletools | Implemented |
| Auto-execution indicator detection | Implemented |
| Combined JSON security reporting | Implemented |
| ZIP integrity and CRC validation | Implemented |
| XML structure validation | Implemented |
| Internal relationship target validation | Implemented |
| Automated test suite | Implemented |
| Document sanitization | Planned |
| Windows desktop GUI | Planned |

## 🏗️ Project Structure

```text
DocShield/
│
├── src/
│   ├── scanner/
│   │   └── document_scanner.py
│   │
│   ├── analyzer/
│   │   └── document_analyzer.py
│   │
│   ├── sanitizer/
│   │
│   ├── validator/
│   │   └── document_validator.py
│   │
│   └── reporting/
│       └── report_generator.py
│
├── tests/
│   └── test_docshield.py
│
├── samples/
├── output/
├── logs/
├── docs/
├── .gitignore
├── LICENSE
├── requirements.txt
└── README.md
```

## ⚙️ Technology Stack

- Python 3
- ZIP-based Office document inspection
- lxml – XML parsing and validation
- oletools – VBA macro analysis
- python-docx – DOCX test document generation
- defusedxml – Secure XML processing support
- pytest – Automated testing
- JSON – Security reporting
- Git and GitHub – Version control

## 🚀 Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/nivianshi/DocShield.git
cd DocShield
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run DocShield

```bash
python -m src.reporting.report_generator
```

Enter the path to a supported `.docx` or `.docm` document when prompted.

The combined JSON report will be saved in the `output/` directory.

## 🔍 Detection and Validation Methodology

DocShield currently performs structural inspection and security analysis of ZIP-based Microsoft Word documents.

### Document Scanner

Examines:

- VBA project references.
- Embedded object directories.
- ActiveX component directories.
- External relationships.
- Selected suspicious XML patterns.
- SHA-256 file hashes.

### Document Analyzer

Uses `oletools` to examine VBA-related content, including:

- VBA macro references.
- Suspicious macro keywords.
- Auto-execution indicators.
- Embedded object and ActiveX references.

### Document Validator

Checks the structural integrity of Word document packages through:

- ZIP archive integrity.
- CRC verification.
- Main Word document presence.
- `[Content_Types].xml` parsing.
- XML and relationship file parsing.
- Missing internal relationship targets.

A `STRUCTURALLY_VALID` result indicates that the implemented structural checks passed. It does not guarantee that Microsoft Word will open the document successfully.

### Security Reporting

Combines scanner and analyzer results into a structured JSON report with an overall assessment.

## 🧪 Testing

DocShield includes automated tests covering:

- Harmless DOCX structural scanning.
- Synthetic VBA project reference detection.
- Invalid document handling.
- Integrated JSON report assessment.
- Clean DOCX package validation.

Run the test suite:

```bash
python -m pytest tests/test_docshield.py -v
```

**Current test result:** 5 passed.

The synthetic VBA fixture contains a harmless dummy marker. These tests validate basic structural detection and reporting behaviour; they do not establish the ability to detect all real-world malware.

## ⚠️ Limitations and Disclaimer

DocShield is an experimental cybersecurity project under active development.

- Finding a VBA project or embedded object does not automatically mean a document is malicious.
- A result of `NO_INDICATORS_FOUND` does not guarantee that a document is safe.
- Current XML pattern matching is preliminary and may produce false positives.
- Structural validation does not guarantee Microsoft Word compatibility.
- Document sanitization is not yet implemented.
- The tool should not replace antivirus software, endpoint protection, or professional malware analysis.

Do not open suspicious documents or enable their macros merely to test this tool. Use isolated, controlled test environments.

## 🗺️ Roadmap

- [x] Initial DOCX/DOCM structural scanner
- [x] SHA-256 hashing
- [x] Document component analysis
- [x] VBA macro analysis using oletools
- [x] Combined JSON reporting
- [x] ZIP integrity validation
- [x] XML and relationship validation
- [x] Initial automated test suite
- [ ] Improved Open XML package validation
- [ ] Suspicious embedded object analysis
- [ ] Safe document sanitization
- [ ] Post-sanitization structural and openability validation
- [ ] Windows desktop GUI
- [ ] Improved security reporting

## 👩‍💻 Author

**Nivedita Dwivedi**

Cybersecurity Analyst | Blue Team | Security Operations

GitHub: https://github.com/nivianshi

---

*DocShield is being developed as an independent cybersecurity learning and engineering project.*
