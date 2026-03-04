import numpy as np
import pandas as pd
from typing import Dict, List, Optional
from statsmodels.tsa.arima.model import ARIMA

from app.schemas.predictions import (
    VelocityHistoryPoint,
    ForecastPoint,
    ForecastPrediction
)


class ForecastService:
    """ARIMA-based time series forecasting service"""
    
    @classmethod
    def forecast_velocity(
        cls,
        velocity_history: List[VelocityHistoryPoint],
        forecast_periods: int = 3
    ) -> ForecastPrediction:
        """
        Forecast future sprint velocity using ARIMA
        
        Args:
            velocity_history: List of historical velocity data points
            forecast_periods: Number of future periods to forecast
            
        Returns:
            ForecastPrediction with forecasts and trend analysis
        """
        
        # Extract velocity values
        velocities = [point.completed_velocity for point in velocity_history]
        
        if len(velocities) < 5:
            # Not enough data for ARIMA, use simple average
            return cls._simple_forecast(velocities, forecast_periods)
        
        try:
            # Fit ARIMA model (p=1, d=1, q=1 as starting point)
            model = ARIMA(velocities, order=(1, 1, 1))
            fitted_model = model.fit()
            
            # Generate forecast
            forecast_result = fitted_model.get_forecast(steps=forecast_periods)
            predictions = forecast_result.predicted_mean
            conf_int = forecast_result.conf_int(alpha=0.05)
            
            forecasts = []
            for i in range(forecast_periods):
                forecasts.append(ForecastPoint(
                    period=i + 1,
                    predicted_velocity=round(float(predictions.iloc[i]), 2),
                    confidence_lower=round(float(conf_int.iloc[i, 0]), 2),
                    confidence_upper=round(float(conf_int.iloc[i, 1]), 2)
                ))
            
            # Determine trend
            trend = cls._analyze_trend(velocities, predictions)
            
            # Generate advice
            advice = cls._generate_forecast_advice(trend, forecasts, velocities)
            
            return ForecastPrediction(
                forecasts=forecasts,
                trend=trend,
                advice=advice
            )
            
        except Exception as e:
            # Fallback to simple forecast on ARIMA failure
            print(f"ARIMA failed, using simple forecast: {e}")
            return cls._simple_forecast(velocities, forecast_periods)
    
    @classmethod
    def _simple_forecast(
        cls,
        velocities: List[float],
        forecast_periods: int
    ) -> ForecastPrediction:
        """Simple moving average forecast as fallback"""
        
        avg_velocity = np.mean(velocities)
        std_velocity = np.std(velocities) if len(velocities) > 1 else avg_velocity * 0.1
        
        forecasts = []
        for i in range(forecast_periods):
            forecasts.append(ForecastPoint(
                period=i + 1,
                predicted_velocity=round(float(avg_velocity), 2),
                confidence_lower=round(float(avg_velocity - 1.96 * std_velocity), 2),
                confidence_upper=round(float(avg_velocity + 1.96 * std_velocity), 2)
            ))
        
        # Simple trend from last 3 values
        if len(velocities) >= 3:
            recent = velocities[-3:]
            if recent[-1] > recent[0] * 1.1:
                trend = "increasing"
            elif recent[-1] < recent[0] * 0.9:
                trend = "decreasing"
            else:
                trend = "stable"
        else:
            trend = "stable"
        
        advice = cls._generate_forecast_advice(trend, forecasts, velocities)
        
        return ForecastPrediction(
            forecasts=forecasts,
            trend=trend,
            advice=advice
        )
    
    @classmethod
    def _analyze_trend(
        cls,
        historical: List[float],
        predictions: pd.Series
    ) -> str:
        """Analyze overall trend from historical and predicted data"""
        
        # Compare recent historical with predictions
        recent_avg = np.mean(historical[-3:]) if len(historical) >= 3 else np.mean(historical)
        predicted_avg = np.mean(predictions)
        
        change_pct = (predicted_avg - recent_avg) / recent_avg * 100 if recent_avg > 0 else 0
        
        if change_pct > 10:
            return "increasing"
        elif change_pct < -10:
            return "decreasing"
        else:
            return "stable"
    
    @classmethod
    def _generate_forecast_advice(
        cls,
        trend: str,
        forecasts: List[ForecastPoint],
        historical: List[float]
    ) -> str:
        """Generate actionable advice based on forecast"""
        
        avg_forecast = np.mean([f.predicted_velocity for f in forecasts])
        avg_historical = np.mean(historical)
        
        if trend == "increasing":
            return (
                f"Velocity is trending upward. Expected average: {avg_forecast:.1f} points. "
                "Consider maintaining current practices and team stability."
            )
        elif trend == "decreasing":
            return (
                f"Velocity is trending downward. Expected average: {avg_forecast:.1f} points. "
                "Review recent blockers, team changes, or process issues that may be impacting delivery."
            )
        else:
            return (
                f"Velocity is stable around {avg_forecast:.1f} points. "
                "This is a good baseline for capacity planning."
            )
