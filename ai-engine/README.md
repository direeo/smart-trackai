# SmartTrackAI AI Engine

FastAPI service for ML predictions with SHAP explainability.

## Models
- **Attrition Prediction**: Random Forest classifier for HR attrition risk
- **Performance Risk**: Random Forest for performance indicators
- **Sprint Velocity**: ARIMA for time-series forecasting

## Setup

```bash
# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Run server
uvicorn app.main:app --reload --port 8000
```

## API Endpoints

- `POST /predict/attrition` - HR attrition prediction
- `POST /predict/velocity` - Sprint velocity prediction
- `POST /forecast/velocity` - ARIMA time-series forecast
- `GET /health` - Health check
