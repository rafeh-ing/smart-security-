# Dataset Pipeline

## Phase 1 - Collection

Sources:

- OWASP ZAP reports
- Vulnerable web applications

Applications:

- Juice Shop
- DVWA
- WebGoat
- bWAPP
- Mutillidae
- OWASP Benchmark

---

## Phase 2 - Processing

Steps:

1. Merge JSON reports
2. Normalize alert format
3. Remove duplicates
4. Filter low value alerts

---

## Phase 3 - Labeling

Labels:

TP:
Confirmed vulnerability

FP:
Scanner false positive

---

## Phase 4 - Machine Learning

Models:

- Random Forest
- XGBoost

Evaluation:

- Accuracy
- Precision
- Recall
- F1-score
