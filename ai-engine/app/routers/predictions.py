from fastapi import APIRouter, HTTPException
import numpy as np

from app.schemas.predictions import (
    HRAttritionInput,
    AttritionPrediction,
    VelocityInput,
    VelocityPrediction,
    ForecastInput,
    ForecastPrediction,
    FeatureImpact,
    RiskLevel
)
from app.services.model_loader import ModelLoader
from app.services.shap_explainer import ShapExplainer
from app.services.forecast_service import ForecastService


router = APIRouter()


# Feature names for HR model (must match training order)
HR_FEATURE_NAMES = [
    "age", "business_travel", "daily_rate", "department", "distance_from_home",
    "education", "education_field", "environment_satisfaction", "gender",
    "hourly_rate", "job_involvement", "job_level", "job_role", "job_satisfaction",
    "marital_status", "monthly_income", "monthly_rate", "num_companies_worked",
    "over_time", "percent_salary_hike", "performance_rating", "relationship_satisfaction",
    "stock_option_level", "total_working_years", "training_times_last_year",
    "work_life_balance", "years_at_company", "years_in_current_role",
    "years_since_last_promotion", "years_with_curr_manager"
]

VELOCITY_FEATURE_NAMES = [
    "sprint_length", "num_developers", "total_issues", "punted_issues",
    "completed_issues", "avg_story_points", "blockers_count"
]


@router.post("/attrition", response_model=AttritionPrediction)
async def predict_attrition(input_data: HRAttritionInput):
    """
    Predict employee attrition risk with SHAP explanation
    
    Returns risk score, probability, risk level, top contributing factors,
    and actionable advice.
    """
    
    model = ModelLoader.get_attrition_model()
    explainer = ModelLoader.get_attrition_explainer()
    
    # Prepare input features
    features = _prepare_hr_features(input_data)
    
    probability = None
    risk_score = None
    
    # Try real model prediction with fallback to mock
    if model is not None:
        try:
            probability = float(model.predict_proba(features)[0][1])
            risk_score = probability
        except Exception as e:
            print(f"⚠️ Model prediction failed: {e}")
            # Fall through to mock calculation
    
    # Fallback: Mock prediction
    if probability is None:
        risk_score = _calculate_mock_attrition_risk(input_data)
        probability = risk_score
    
    # Get SHAP explanation with fallback
    try:
        top_factors, advice = ShapExplainer.explain_prediction(
            explainer=explainer,
            input_data=features,
            feature_names=HR_FEATURE_NAMES,
            prediction_type="attrition",
            top_n=5
        )
    except Exception as e:
        print(f"⚠️ SHAP explanation failed: {e}")
        # Use mock explanation
        top_factors, advice = ShapExplainer.explain_prediction(
            explainer=None,
            input_data=features,
            feature_names=HR_FEATURE_NAMES,
            prediction_type="attrition",
            top_n=5
        )
    
    risk_level = ShapExplainer.determine_risk_level(probability)
    
    return AttritionPrediction(
        risk_score=round(risk_score, 3),
        probability=round(probability, 3),
        risk_level=risk_level,
        top_factors=top_factors,
        advice=advice
    )


@router.post("/velocity", response_model=VelocityPrediction)
async def predict_velocity(input_data: VelocityInput):
    """
    Predict sprint velocity with SHAP explanation
    
    Returns predicted velocity, confidence intervals, top contributing factors,
    and actionable advice.
    """
    
    model = ModelLoader.get_velocity_model()
    explainer = ModelLoader.get_velocity_explainer()
    
    # Prepare input features
    features = _prepare_velocity_features(input_data)
    
    if model is not None:
        # Real prediction
        predicted_velocity = float(model.predict(features)[0])
    else:
        # Mock prediction for demo
        predicted_velocity = _calculate_mock_velocity(input_data)
    
    # Calculate confidence interval (simplified)
    std_estimate = predicted_velocity * 0.15
    confidence_low = predicted_velocity - 1.96 * std_estimate
    confidence_high = predicted_velocity + 1.96 * std_estimate
    
    # Get SHAP explanation
    top_factors, advice = ShapExplainer.explain_prediction(
        explainer=explainer,
        input_data=features,
        feature_names=VELOCITY_FEATURE_NAMES,
        prediction_type="velocity",
        top_n=5
    )
    
    return VelocityPrediction(
        predicted_velocity=round(predicted_velocity, 2),
        confidence_interval_low=round(max(0, confidence_low), 2),
        confidence_interval_high=round(confidence_high, 2),
        top_factors=top_factors,
        advice=advice
    )


@router.post("/forecast", response_model=ForecastPrediction)
async def forecast_velocity(input_data: ForecastInput):
    """
    Forecast future sprint velocity using ARIMA time-series analysis
    
    Returns forecasted velocities, confidence bounds, trend direction,
    and planning advice.
    """
    
    if len(input_data.velocity_history) < 3:
        raise HTTPException(
            status_code=400,
            detail="At least 3 historical data points required for forecasting"
        )
    
    return ForecastService.forecast_velocity(
        velocity_history=input_data.velocity_history,
        forecast_periods=input_data.forecast_periods
    )


@router.get("/models/status")
async def get_models_status():
    """Check which ML models are loaded and available"""
    return ModelLoader.models_available()


# ==================== Helper Functions ====================

def _prepare_hr_features(input_data: HRAttritionInput) -> np.ndarray:
    """Convert HR input to feature array for model"""
    # This would include proper encoding in production
    features = [
        input_data.age,
        1 if input_data.business_travel == "Travel_Frequently" else 0,
        input_data.daily_rate,
        hash(input_data.department) % 100,
        input_data.distance_from_home,
        input_data.education,
        hash(input_data.education_field) % 100,
        input_data.environment_satisfaction,
        1 if input_data.gender == "Male" else 0,
        input_data.hourly_rate,
        input_data.job_involvement,
        input_data.job_level,
        hash(input_data.job_role) % 100,
        input_data.job_satisfaction,
        hash(input_data.marital_status) % 3,
        input_data.monthly_income,
        input_data.monthly_rate,
        input_data.num_companies_worked,
        1 if input_data.over_time == "Yes" else 0,
        input_data.percent_salary_hike,
        input_data.performance_rating,
        input_data.relationship_satisfaction,
        input_data.stock_option_level,
        input_data.total_working_years,
        input_data.training_times_last_year,
        input_data.work_life_balance,
        input_data.years_at_company,
        input_data.years_in_current_role,
        input_data.years_since_last_promotion,
        input_data.years_with_curr_manager
    ]
    return np.array([features])


def _prepare_velocity_features(input_data: VelocityInput) -> np.ndarray:
    """Convert velocity input to feature array for model"""
    features = [
        input_data.sprint_length,
        input_data.num_developers,
        input_data.total_issues,
        input_data.punted_issues_last_sprint or 0,
        input_data.completed_issues_last_sprint or 0,
        input_data.avg_story_points_per_issue or 5.0,
        input_data.blockers_count or 0
    ]
    return np.array([features])


def _calculate_mock_attrition_risk(input_data: HRAttritionInput) -> float:
    """Calculate mock attrition risk for demo purposes"""
    risk = 0.2  # Base risk
    
    # Overtime impact
    if input_data.over_time == "Yes":
        risk += 0.15
    
    # Satisfaction impacts
    if input_data.job_satisfaction <= 2:
        risk += 0.15
    if input_data.work_life_balance <= 2:
        risk += 0.12
    if input_data.environment_satisfaction <= 2:
        risk += 0.08
    
    # Tenure and growth
    if input_data.years_since_last_promotion > 4:
        risk += 0.10
    if input_data.years_at_company < 2:
        risk += 0.08
    
    # Income
    if input_data.monthly_income < 4000:
        risk += 0.10
    
    return min(0.95, max(0.05, risk))


def _calculate_mock_velocity(input_data: VelocityInput) -> float:
    """Calculate mock velocity for demo purposes"""
    # Base velocity calculation
    base_velocity = input_data.num_developers * 8  # ~8 points per dev
    
    # Adjust for sprint length
    if input_data.sprint_length == 2:
        base_velocity *= 1.0
    elif input_data.sprint_length == 1:
        base_velocity *= 0.5
    else:
        base_velocity *= 1.5
    
    # Reduce for blockers
    blocker_impact = (input_data.blockers_count or 0) * 2
    
    # Reduce for historically punted issues
    punt_impact = (input_data.punted_issues_last_sprint or 0) * 1.5
    
    return max(10, base_velocity - blocker_impact - punt_impact)
