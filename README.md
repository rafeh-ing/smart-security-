#  Smart Security App

**A machine learning–assisted web application security analysis platform built around OWASP ZAP.**

Import or run vulnerability scans, enrich the results with ML-based predictions, get recommended payloads from a curated library, and verify findings using external security tools — all through an interactive dashboard.

![Python](https://img.shields.io/badge/python-3.11+-blue.svg)
![Docker](https://img.shields.io/badge/docker-ready-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

---

##  Features

-  **Import OWASP ZAP scan reports** — supports XML and JSON formats
-  **Live web application scanning** — trigger scans directly from the UI
-  **ML-assisted prioritization** — classifies vulnerabilities by likelihood of being genuine
-  **Payload recommendation engine** — suggests relevant payloads based on vulnerability type
-  **Verification with external tools**:
  - [sqlmap](https://sqlmap.org/) — SQL Injection
  - [XSStrike](https://github.com/s0md3v/XSStrike) — Cross-Site Scripting
-  **Interactive Streamlit dashboard** — visualize and manage findings
- 🐳 **Docker support** — one-command deployment with all dependencies

---

##  Project Structure

```
smart-security-dataset/
├── payload_engine/          # Payload recommendation subsystem
│   ├── api/                 # Payload service endpoints
│   ├── artifacts/           # Trained ML models and curated payload datasets
│   ├── parsers/              # Payload format parsers
│   ├── services/             # Core recommendation logic
│   └── raw/                  # Raw payload collections
│
├── src/                      # Core application source
│   ├── verifiers/             # sqlmap and XSStrike integration modules
│   ├── run_scan.py            # Scan orchestration entrypoint
│   └── run_scan_with_capture.py
│
├── ui/                        # Streamlit dashboard application
│   └── pages/                 # Modular UI views
│
├── Dockerfile.api             # FastAPI service container definition
├── Dockerfile.ui              # Streamlit UI container definition
├── docker-compose.yml         # Multi-service orchestration
└── README.md
```

---

##  Requirements

**Docker (preferred)**
- Docker Engine ≥ 20.10
- Docker Compose ≥ 2.0

**Local Development (optional)**
- Python 3.11+
- OWASP ZAP (standalone or Dockerised)
- sqlmap (optional, for verification)
- XSStrike (optional, for verification)

---

##  Installation

Clone the repository:

```bash
git clone https://github.com/rafeh-ing/smart-security-.git
cd smart-security-dataset
```

### Running with Docker

Build and start all services:

```bash
docker compose up --build
```

Once the stack is healthy, access:

| Service       | URL                                            |
|---------------|-------------------------------------------------|
| Streamlit UI  | http://localhost:8501                           |
| FastAPI API   | http://localhost:8000 (interactive docs at `/docs`) |

To shut down:

```bash
docker compose down
```

---

##  Usage

### 1. Performing a Live Scan

1. Open the dashboard at `http://localhost:8501`.
2. Navigate to the **Live Scan** page.
3. Enter the target URL (e.g., `http://testphp.vulnweb.com`).
4. Click **Start Scan** and monitor progress in real time.
5. Once complete, review:
   - Vulnerability listings and severity
   - ML confidence scores and prioritisation
   - Recommended payloads for each finding
   - Automated verification results (if supported tools are available)

### 2. Importing an Existing Report

Upload a previously generated OWASP ZAP report (XML or JSON) via the dashboard to perform retrospective analysis, enrichment, and verification without re-scanning.

---

##  Verification Tools

The verification module automatically invokes external testing utilities when present inside the API container:

- **sqlmap** — automates detection and exploitation of SQL injection flaws
- **XSStrike** — advanced XSS detection and validation

If a tool is not installed, verification for the corresponding category is gracefully skipped with a logged warning, ensuring uninterrupted workflow execution.

---

##  Machine Learning

The platform extracts a comprehensive feature set from each ZAP alert to drive its predictive model:

- Alert confidence and risk levels
- Evidence presence and payload reflection patterns
- HTTP method and parameter location (query, body, headers)
- Vulnerability category and CWE mapping

Using a scikit-learn classifier trained on labelled vulnerability data, the system assigns a true-positive probability to each finding — enabling security teams to triage alerts efficiently and focus on high-impact issues.

---

##  Payload Library

The project maintains a curated payload dataset compiled from trusted public security resources. The payload engine:

- Categorises payloads by vulnerability type (SQLi, XSS, LFI, etc.)
- Ranks suggestions based on contextual relevance and historical effectiveness
- Delivers actionable payloads tailored to each detected vulnerability

This capability significantly accelerates penetration testing and validation workflows.

---

## 🐳 Docker Services

| Service      | Container Name | Port | Purpose                                 |
|--------------|-----------------|------|------------------------------------------|
| Streamlit UI | `smart-ui`      | 8501 | Frontend dashboard and visualisation     |
| FastAPI API  | `smart-api`     | 8000 | Backend logic, scanning, verification    |
| OWASP ZAP    | `smart-zap`     | 8080 | ZAP daemon for active scanning           |

All services are defined in `docker-compose.yml` and can be customised or scaled as needed.

---

##  Technologies

- **Python 3.11** — Core application language
- **FastAPI** — High-performance, asynchronous API framework
- **Streamlit** — Rapid-development data dashboard
- **Docker** — Containerisation and orchestration
- **OWASP ZAP** — Industry-standard web vulnerability scanner
- **scikit-learn** — Machine learning for predictive analytics
- **pandas** — Data manipulation and transformation
- **sqlmap** — Automated SQL injection testing
- **XSStrike** — Advanced XSS detection

---

## ⚠️ Disclaimer

> This project is strictly for **educational purposes and authorised security testing only**. You must hold explicit, written permission from the system owner before initiating any scan. Unauthorised scanning is illegal and constitutes a violation of computer misuse laws. The authors assume no liability for misuse or damage arising from the use of this software.

---

