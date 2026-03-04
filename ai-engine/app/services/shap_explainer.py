import numpy as np
from typing import Dict, List, Any, Optional
import shap

from app.schemas.predictions import FeatureImpact, RiskLevel


class ShapExplainer:
    """SHAP-based explainability service for ML predictions"""
    
    # Human-readable feature descriptions
    FEATURE_DESCRIPTIONS = {
        # HR Features
        "age": "Employee age",
        "over_time": "Working overtime",
        "monthly_income": "Monthly salary level",
        "job_satisfaction": "Job satisfaction rating",
        "work_life_balance": "Work-life balance score",
        "years_at_company": "Years with the company",
        "years_since_last_promotion": "Time since last promotion",
        "environment_satisfaction": "Work environment satisfaction",
        "relationship_satisfaction": "Relationship with colleagues",
        "job_involvement": "Level of job involvement",
        "distance_from_home": "Distance from home to work",
        "num_companies_worked": "Number of previous employers",
        "total_working_years": "Total years of working experience",
        "training_times_last_year": "Training sessions attended",
        "stock_option_level": "Stock option allocation",
        "percent_salary_hike": "Recent salary increase percentage",
        "job_level": "Job level/seniority",
        "performance_rating": "Performance rating",
        
        # Sprint/Velocity Features
        "sprint_length": "Sprint duration",
        "num_developers": "Number of developers",
        "total_issues": "Total issues in sprint",
        "punted_issues": "Issues moved to next sprint",
        "completed_issues": "Completed issues",
        "blockers_count": "Number of blockers",
        "avg_story_points": "Average story points per issue",
    }
    
    # Advice templates based on features
    ATTRITION_ADVICE = {
        "over_time": "Consider reviewing overtime policies and workload distribution",
        "job_satisfaction": "Focus on improving job satisfaction through feedback and growth opportunities",
        "work_life_balance": "Address work-life balance concerns through flexible arrangements",
        "years_since_last_promotion": "Review career progression pathways and promotion timelines",
        "monthly_income": "Evaluate compensation competitiveness in the market",
        "environment_satisfaction": "Improve work environment and team dynamics",
        "job_involvement": "Increase engagement through meaningful project assignments",
        "distance_from_home": "Consider remote work options or flexible schedules",
    }
    
    VELOCITY_ADVICE = {
        "blockers_count": "Focus on reducing blockers through better sprint planning",
        "num_developers": "Adjust team size or improve collaboration",
        "sprint_length": "Optimize sprint duration based on team capacity",
        "punted_issues": "Improve estimation accuracy to reduce punted issues",
        "total_issues": "Balance workload to match team velocity",
    }
    
    @classmethod
    def explain_prediction(
        cls,
        explainer: Any,
        input_data: np.ndarray,
        feature_names: List[str],
        prediction_type: str = "attrition",
        top_n: int = 5
    ) -> tuple[List[FeatureImpact], str]:
        """
        Generate SHAP explanation for a prediction
        
        Returns:
            tuple: (list of top feature impacts, advice string)
        """
        if explainer is None:
            # Return mock explanation if explainer not available
            return cls._generate_mock_explanation(feature_names, prediction_type, top_n)
        
        # Get SHAP values
        shap_values = explainer.shap_values(input_data)
        
        # Handle multi-class output (take positive class for binary)
        if isinstance(shap_values, list):
            shap_values = shap_values[1]  # Positive class
        
        # Get feature importance
        feature_importance = []
        for i, (name, value) in enumerate(zip(feature_names, shap_values[0])):
            feature_importance.append({
                "feature": name,
                "shap_value": abs(value),
                "direction": "negative" if value > 0 else "positive",  # Higher = more risk
                "raw_value": float(value)
            })
        
        # Sort by absolute importance
        feature_importance.sort(key=lambda x: x["shap_value"], reverse=True)
        
        # Build top factors
        top_factors = []
        for item in feature_importance[:top_n]:
            feature = item["feature"]
            description = cls.FEATURE_DESCRIPTIONS.get(
                feature, 
                feature.replace("_", " ").title()
            )
            
            top_factors.append(FeatureImpact(
                feature=feature,
                impact=round(item["shap_value"], 3),
                direction=item["direction"],
                description=description
            ))
        
        # Generate advice
        advice = cls._generate_advice(top_factors, prediction_type)
        
        return top_factors, advice
    
    @classmethod
    def _generate_mock_explanation(
        cls,
        feature_names: List[str],
        prediction_type: str,
        top_n: int
    ) -> tuple[List[FeatureImpact], str]:
        """Generate mock explanation when model not available"""
        
        # Mock important features based on prediction type
        if prediction_type == "attrition":
            mock_features = [
                ("over_time", 0.25, "negative"),
                ("job_satisfaction", 0.18, "positive"),
                ("work_life_balance", 0.15, "positive"),
                ("years_since_last_promotion", 0.12, "negative"),
                ("monthly_income", 0.10, "positive"),
            ]
        else:  # velocity
            mock_features = [
                ("blockers_count", 0.22, "negative"),
                ("num_developers", 0.18, "positive"),
                ("sprint_length", 0.14, "negative"),
                ("completed_issues", 0.12, "positive"),
                ("avg_story_points", 0.08, "negative"),
            ]
        
        top_factors = []
        for feature, impact, direction in mock_features[:top_n]:
            description = cls.FEATURE_DESCRIPTIONS.get(
                feature,
                feature.replace("_", " ").title()
            )
            top_factors.append(FeatureImpact(
                feature=feature,
                impact=impact,
                direction=direction,
                description=description
            ))
        
        advice = cls._generate_advice(top_factors, prediction_type)
        return top_factors, advice
    
    @classmethod
    def _generate_advice(
        cls,
        top_factors: List[FeatureImpact],
        prediction_type: str
    ) -> str:
        """Generate human-readable advice based on top factors"""
        
        advice_dict = cls.ATTRITION_ADVICE if prediction_type == "attrition" else cls.VELOCITY_ADVICE
        
        advice_parts = []
        for factor in top_factors[:3]:  # Top 3 actionable items
            if factor.feature in advice_dict:
                advice_parts.append(advice_dict[factor.feature])
        
        if advice_parts:
            return "To improve outcomes: " + ". ".join(advice_parts) + "."
        else:
            return "Focus on the top contributing factors to improve this prediction."
    
    @classmethod
    def determine_risk_level(cls, probability: float) -> RiskLevel:
        """Determine risk level based on probability"""
        if probability >= 0.75:
            return RiskLevel.CRITICAL
        elif probability >= 0.50:
            return RiskLevel.HIGH
        elif probability >= 0.25:
            return RiskLevel.MEDIUM
        else:
            return RiskLevel.LOW
