"""
Leak detection using trained models
"""
import pandas as pd
import numpy as np
import joblib
from pathlib import Path
import logging
from config import MODELS_DIR

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class LeakDetector:
    """Detect leaks using trained models"""
    
    def __init__(self, model_name='random_forest', model_path=None):
        """
        Initialize LeakDetector
        
        Args:
            model_name: Name of the model to use
            model_path: Path to model file (auto-detected if None)
        """
        self.model_name = model_name
        self.model = None
        
        if model_path is None:
            model_path = MODELS_DIR / f"{model_name}_model.pkl"
        
        self.load_model(model_path)
    
    def load_model(self, model_path):
        """
        Load trained model
        
        Args:
            model_path: Path to model file
        """
        try:
            self.model = joblib.load(model_path)
            logger.info(f"Model loaded from {model_path}")
        except FileNotFoundError:
            logger.error(f"Model file not found: {model_path}")
            raise
        except Exception as e:
            logger.error(f"Error loading model: {str(e)}")
            raise
    
    def predict(self, data, threshold=0.5):
        """
        Predict leak probability
        
        Args:
            data: Input DataFrame or array
            threshold: Probability threshold for leak detection
            
        Returns:
            Dictionary with predictions
        """
        if self.model is None:
            raise ValueError("Model not loaded. Please load a model first.")
        
        # Convert to DataFrame if needed
        if isinstance(data, np.ndarray):
            data = pd.DataFrame(data)
        elif not isinstance(data, pd.DataFrame):
            raise ValueError("Input must be a DataFrame or numpy array")
        
        # Ensure only numeric columns
        data = data.select_dtypes(include=[np.number])
        
        # Get predictions
        if hasattr(self.model, 'predict_proba'):
            probabilities = self.model.predict_proba(data)[:, 1]
            predictions = (probabilities >= threshold).astype(int)
        else:
            predictions = self.model.predict(data)
            probabilities = None
        
        results = {
            'predictions': predictions,
            'probabilities': probabilities if probabilities is not None else None,
            'leak_detected': predictions == 1,
        }
        
        return results
    
    def predict_single(self, features_dict, threshold=0.5):
        """
        Predict for a single sample
        
        Args:
            features_dict: Dictionary of feature values
            threshold: Probability threshold
            
        Returns:
            Dictionary with prediction result
        """
        # Convert to DataFrame
        df = pd.DataFrame([features_dict])
        
        results = self.predict(df, threshold)
        
        return {
            'leak_detected': bool(results['predictions'][0]),
            'leak_probability': float(results['probabilities'][0]) if results['probabilities'] is not None else None,
            'confidence': 'high' if results['probabilities'] is not None and results['probabilities'][0] > 0.8 else 'medium' if results['probabilities'] is not None and results['probabilities'][0] > 0.5 else 'low'
        }
    
    def batch_predict(self, data, threshold=0.5):
        """
        Batch prediction with detailed results
        
        Args:
            data: Input DataFrame
            threshold: Probability threshold
            
        Returns:
            DataFrame with predictions and probabilities
        """
        results = self.predict(data, threshold)
        
        output_df = data.copy()
        output_df['leak_detected'] = results['predictions']
        if results['probabilities'] is not None:
            output_df['leak_probability'] = results['probabilities']
            output_df['confidence'] = output_df['leak_probability'].apply(
                lambda x: 'high' if x > 0.8 else 'medium' if x > 0.5 else 'low'
            )
        
        return output_df

