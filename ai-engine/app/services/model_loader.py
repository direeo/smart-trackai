import os
import joblib
from pathlib import Path
from typing import Optional


class ModelLoader:
    """Singleton model loader for ML models"""
    
    _attrition_model = None
    _velocity_model = None
    _attrition_explainer = None
    _velocity_explainer = None
    
    MODEL_DIR = Path(__file__).parent.parent.parent / "ml_models"
    
    @classmethod
    def load_all_models(cls):
        """Load all available models on startup"""
        cls._load_attrition_model()
        cls._load_velocity_model()
    
    @classmethod
    def _load_attrition_model(cls):
        """Load HR attrition model if exists"""
        model_path = cls.MODEL_DIR / "attrition_model.joblib"
        explainer_path = cls.MODEL_DIR / "attrition_explainer.joblib"
        
        if model_path.exists():
            cls._attrition_model = joblib.load(model_path)
            print(f"✅ Loaded attrition model from {model_path}")
        else:
            print(f"⚠️ Attrition model not found at {model_path}")
            
        if explainer_path.exists():
            cls._attrition_explainer = joblib.load(explainer_path)
            print(f"✅ Loaded attrition explainer from {explainer_path}")
    
    @classmethod
    def _load_velocity_model(cls):
        """Load velocity prediction model if exists"""
        model_path = cls.MODEL_DIR / "velocity_model.joblib"
        explainer_path = cls.MODEL_DIR / "velocity_explainer.joblib"
        
        if model_path.exists():
            cls._velocity_model = joblib.load(model_path)
            print(f"✅ Loaded velocity model from {model_path}")
        else:
            print(f"⚠️ Velocity model not found at {model_path}")
            
        if explainer_path.exists():
            cls._velocity_explainer = joblib.load(explainer_path)
            print(f"✅ Loaded velocity explainer from {explainer_path}")
    
    @classmethod
    def get_attrition_model(cls):
        return cls._attrition_model
    
    @classmethod
    def get_velocity_model(cls):
        return cls._velocity_model
    
    @classmethod
    def get_attrition_explainer(cls):
        return cls._attrition_explainer
    
    @classmethod
    def get_velocity_explainer(cls):
        return cls._velocity_explainer
    
    @classmethod
    def models_available(cls) -> dict:
        """Check which models are available"""
        return {
            "attrition": cls._attrition_model is not None,
            "velocity": cls._velocity_model is not None,
            "attrition_explainer": cls._attrition_explainer is not None,
            "velocity_explainer": cls._velocity_explainer is not None
        }
