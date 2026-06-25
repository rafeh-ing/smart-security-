# Dataset

The full generated dataset is not stored in Git because of size.

Pipeline:

ZAP Reports
    |
    v
Normalization
    |
    v
Deduplication
    |
    v
Automatic labeling
    |
    v
Noise reduction

Final dataset statistics:

- Samples: 29,342
- Applications: 6
- Categories: 19
- TP: 14,854
- FP: 14,488

The dataset can be regenerated using the scripts in src/.
