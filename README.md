# StudySegment

Unsupervised grouping of study patterns for AIC354, Machine Learning Fundamentals, COMSATS University Islamabad, Sahiwal Campus.

The pipeline keeps a planted label out of every fit and runs K-means (scikit-learn and NumPy), silhouette and elbow curves, hierarchical clustering, four linkages, PCA, a small self-organising map, competitive learning, and a Gaussian mixture. The rows are synthetic.

## Run

```bash
pip install -r requirements.txt
python src/run_analysis.py
python tests/test_pipeline.py
```

`src/run_analysis.py` rewrites `data/students.csv`, `docs/figures/`, and `docs/metrics.json`.

`tests/test_pipeline.py` is expected to fail on the K = 1 silhouette call. That failure is recorded in the report. The pipeline itself skips that call.

## Report

The write-up is `docs/StudySegment-Project-Report.pdf`.

Author: Areeb Tahir (FA23-BCS-468)
