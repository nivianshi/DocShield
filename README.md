# 🛡️ DocShield

**A Python-based security tool for inspecting Microsoft Word documents (.docx and .docm).**

DocShield is an ongoing cybersecurity project focused on identifying potentially suspicious components within Microsoft Word documents, generating security reports, and eventually providing document sanitization capabilities.

The project is inspired by practical document security challenges and aims to make Word document inspection more accessible to security analysts.

## 🎯 Project Objectives

- Inspect the internal structure of Word documents.
- Identify macro-related components.
- Detect embedded OLE objects and ActiveX components.
- Inspect external document relationships.
- Identify potentially suspicious XML patterns.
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
| Combined JSON security reporting | Implemented |
| Detailed VBA macro analysis | Planned |
| Document sanitization | Planned |
| Windows GUI | Planned |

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
│   └── reporting/
│       └── report_generator.py
│
├── tests/
├── samples/
├── output/
├── logs/
├── docs/
├── .gitignore
└── README.md
```

## ⚙️ Technology Stack

- Python
- ZIP-based Office document inspection
- lxml
- oletools (planned for detailed VBA analysis)
- JSON reporting
- Git and GitHub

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
pip install lxml
```

### 4. Run DocShield

```bash
python -m src.reporting.report_generator
```

Enter the path to a supported `.docx` or `.docm` document when prompted.

The combined JSON report will be saved in the `output/` directory.

## 🔍 Detection Methodology

DocShield currently performs structural inspection of ZIP-based Microsoft Word documents.

It examines:

- VBA project references.
- Embedded object directories.
- ActiveX component directories.
- External relationships in relationship XML files.
- Selected XML patterns.

The scanner also calculates a SHA-256 hash to support file identification and investigation.

## 🧪 Testing

Initial development tests include:

- A harmless DOCX document.
- A synthetic DOCM ZIP fixture containing a dummy VBA project marker.

These tests validate basic structural detection and reporting behaviour. They do not establish the ability to detect actual malware.

## ⚠️ Limitations and Disclaimer

DocShield is an experimental cybersecurity project under active development.

- Finding a VBA project or embedded object does not automatically mean a document is malicious.
- A result of `NO_INDICATORS_FOUND` does not guarantee that a document is safe.
- Current XML pattern matching is preliminary and may produce false positives.
- Detailed VBA source analysis is not yet implemented.
- Document sanitization is not yet implemented.
- The tool should not replace antivirus software, endpoint protection, or professional malware analysis.

Do not open suspicious documents or enable their macros merely to test this tool. Use isolated, controlled test environments.

## 🗺️ Roadmap

- [x] Initial DOCX/DOCM structural scanner
- [x] SHA-256 hashing
- [x] Basic document component analyzer
- [x] Combined JSON reporting
- [ ] Detailed VBA macro analysis using oletools
- [ ] Improved XML and relationship analysis
- [ ] Suspicious embedded object analysis
- [ ] Automated test suite
- [ ] Safe document sanitization
- [ ] Windows desktop GUI
- [ ] Improved security reporting

## 👩‍💻 Author

**Nivedita Dwivedi**

Cybersecurity Analyst | Blue Team | Security Operations

GitHub: https://github.com/nivianshi

---

*DocShield is being developed as an independent cybersecurity learning and engineering project.*