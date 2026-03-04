from pydantic import BaseModel
from typing import List, Optional
from enum import Enum


class RiskLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


# ==================== HR Attrition ====================

class HRAttritionInput(BaseModel):
    """Input features for HR attrition prediction"""
    age: int
    business_travel: str  # Travel_Rarely, Travel_Frequently, Non-Travel
    daily_rate: int
    department: str
    distance_from_home: int
    education: int  # 1-5
    education_field: str
    environment_satisfaction: int  # 1-4
    gender: str
    hourly_rate: int
    job_involvement: int  # 1-4
    job_level: int
    job_role: str
    job_satisfaction: int  # 1-4
    marital_status: str
    monthly_income: int
    monthly_rate: int
    num_companies_worked: int
    over_time: str  # Yes/No
    percent_salary_hike: int
    performance_rating: int  # 1-4
    relationship_satisfaction: int  # 1-4
    stock_option_level: int
    total_working_years: int
    training_times_last_year: int
    work_life_balance: int  # 1-4
    years_at_company: int
    years_in_current_role: int
    years_since_last_promotion: int
    years_with_curr_manager: int


class FeatureImpact(BaseModel):
    """SHAP feature impact explanation"""
    feature: str
    impact: float
    direction: str  # positive, negative
    description: str


class AttritionPrediction(BaseModel):
    """Output for attrition prediction"""
    risk_score: float
    probability: float
    risk_level: RiskLevel
    top_factors: List[FeatureImpact]
    advice: str


# ==================== Sprint Velocity ====================

class VelocityInput(BaseModel):
    """Input features for sprint velocity prediction"""
    sprint_length: int
    num_developers: int
    total_issues: int
    punted_issues_last_sprint: Optional[int] = 0
    completed_issues_last_sprint: Optional[int] = 0
    avg_story_points_per_issue: Optional[float] = 5.0
    blockers_count: Optional[int] = 0


class VelocityPrediction(BaseModel):
    """Output for velocity prediction"""
    predicted_velocity: float
    confidence_interval_low: float
    confidence_interval_high: float
    top_factors: List[FeatureImpact]
    advice: str


# ==================== ARIMA Forecast ====================

class VelocityHistoryPoint(BaseModel):
    """Single point in velocity history"""
    sprint_id: str
    completed_velocity: float


class ForecastInput(BaseModel):
    """Input for ARIMA velocity forecasting"""
    velocity_history: List[VelocityHistoryPoint]
    forecast_periods: int = 3


class ForecastPoint(BaseModel):
    """Single forecast point"""
    period: int
    predicted_velocity: float
    confidence_lower: float
    confidence_upper: float


class ForecastPrediction(BaseModel):
    """Output for ARIMA forecast"""
    forecasts: List[ForecastPoint]
    trend: str  # increasing, decreasing, stable
    advice: str
