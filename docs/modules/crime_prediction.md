# ARGUS Sentinel - Crime Prediction & RNN Forecasting Module

Provides real-time severity classification, regression scoring, text NLP classification, spatial hotspot clustering, and RNN future crime-rate forecasting.

## Module Tree Structure

```text
services/crime-prediction-service/
├── Dockerfile
├── pyproject.toml
├── README.md
└── src/
    ├── config.py
    ├── hotspot_forecaster.py
    ├── main.py
    ├── model_trainer.py
    ├── rnn_forecaster.py
    └── text_classifier.py
```

## Workflow Diagram

```mermaid
flowchart LR
    Report[Incident / Scraped Text] --> FeatEng[Feature & TF-IDF Encoders]
    FeatEng --> Clf[Gradient Boosting Classifier]
    FeatEng --> Reg[Random Forest Regressor]
    FeatEng --> NLP[Text Crime Classifier]

    History[Regional Daily Time Series] --> RNN[Elman RNN Forecaster]
    RNN --> FutureRates[7-30 Day Regional Crime Rate Forecast]
```

<details>
<summary>Click to Expand Model Architecture and Metrics</summary>

### Algorithms
- **Severity Classifier**: Multi-class Gradient Boosting with 60 estimators and max depth 4.
- **Severity Regressor**: Random Forest with 50 trees for continuous risk calibration.
- **RNN Temporal Forecaster**: NumPy Elman RNN trained with Backpropagation Through Time (BPTT) on 7-day multivariate regional sequences, supporting `rnn`, `hybrid`, and `moving_avg` modes.
- **Text Crime Classifier**: TF-IDF + Logistic Regression paired with domain entity extraction.

### Key Endpoints
- `POST /predict/severity`: Single incident scoring.
- `POST /predict/batch`: Batch classification.
- `POST /predict/text`: Classify crime type, region, and severity from unstructured text.
- `GET /predict/hotspots`: Geospatial risk clusters across municipal sectors.
- `GET /predict/regions/rates`: Current regional crime rates per 10k.
- `GET /predict/regions/forecast`: RNN multi-step future crime rate predictions.
- `POST /train`: On-demand retraining for both severity ensembles and RNN.
- `GET /metrics`: Current model performance benchmarks.
</details>
