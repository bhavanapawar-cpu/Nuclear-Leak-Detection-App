"""
Model training utilities
"""
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score
import xgboost as xgb
import lightgbm as lgb
from imblearn.over_sampling import SMOTE
import joblib
import logging
from pathlib import Path
from config import MODEL_CONFIG, MODEL_PARAMS, MODELS_DIR

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ModelTrainer:
    """Train machine learning models for leak detection"""
    
    def __init__(self):
        """Initialize ModelTrainer"""
        self.models = {}
        self.trained_models = {}
        self.feature_importance = {}
        
    def prepare_data(self, data, target_col='leak_detected', test_size=None, validation_size=None):
        """
        Prepare data for training
        
        Args:
            data: Input DataFrame
            target_col: Name of target column
            test_size: Test set size (from config if None)
            validation_size: Validation set size (from config if None)
            
        Returns:
            X_train, X_val, X_test, y_train, y_val, y_test
        """
        if test_size is None:
            test_size = MODEL_CONFIG.get('test_size', 0.2)
        if validation_size is None:
            validation_size = MODEL_CONFIG.get('validation_size', 0.1)
        
        # Separate features and target
        X = data.drop(columns=[target_col], errors='ignore')
        y = data[target_col]
        
        # Remove non-numeric columns
        X = X.select_dtypes(include=[np.number])
        
        # Split into train, validation, and test sets
        X_temp, X_test, y_temp, y_test = train_test_split(
            X, y, test_size=test_size, random_state=MODEL_CONFIG.get('random_state', 42),
            stratify=y
        )
        
        val_size_adjusted = validation_size / (1 - test_size)
        X_train, X_val, y_train, y_val = train_test_split(
            X_temp, y_temp, test_size=val_size_adjusted,
            random_state=MODEL_CONFIG.get('random_state', 42),
            stratify=y_temp
        )
        
        logger.info(f"Data split - Train: {X_train.shape}, Val: {X_val.shape}, Test: {X_test.shape}")
        logger.info(f"Target distribution - Train: {y_train.value_counts().to_dict()}")
        
        return X_train, X_val, X_test, y_train, y_val, y_test
    
    def apply_smote(self, X_train, y_train):
        """
        Apply SMOTE for handling class imbalance
        
        Args:
            X_train: Training features
            y_train: Training target
            
        Returns:
            X_resampled, y_resampled
        """
        smote = SMOTE(random_state=MODEL_CONFIG.get('random_state', 42))
        X_resampled, y_resampled = smote.fit_resample(X_train, y_train)
        
        logger.info(f"SMOTE applied - Before: {X_train.shape}, After: {X_resampled.shape}")
        return X_resampled, y_resampled
    
    def train_random_forest(self, X_train, y_train, params=None):
        """
        Train Random Forest model
        
        Args:
            X_train: Training features
            y_train: Training target
            params: Model parameters
            
        Returns:
            Trained model
        """
        if params is None:
            params = MODEL_PARAMS.get('random_forest', {})
        
        model = RandomForestClassifier(**params)
        model.fit(X_train, y_train)
        
        logger.info("Random Forest model trained")
        self.trained_models['random_forest'] = model
        return model
    
    def train_xgboost(self, X_train, y_train, params=None):
        """
        Train XGBoost model
        
        Args:
            X_train: Training features
            y_train: Training target
            params: Model parameters
            
        Returns:
            Trained model
        """
        if params is None:
            params = MODEL_PARAMS.get('xgboost', {})
        
        model = xgb.XGBClassifier(**params)
        model.fit(X_train, y_train)
        
        logger.info("XGBoost model trained")
        self.trained_models['xgboost'] = model
        return model
    
    def train_lightgbm(self, X_train, y_train, params=None):
        """
        Train LightGBM model
        
        Args:
            X_train: Training features
            y_train: Training target
            params: Model parameters
            
        Returns:
            Trained model
        """
        if params is None:
            params = MODEL_PARAMS.get('lightgbm', {})
        
        model = lgb.LGBMClassifier(**params)
        model.fit(X_train, y_train)
        
        logger.info("LightGBM model trained")
        self.trained_models['lightgbm'] = model
        return model
    
    def train_svm(self, X_train, y_train, params=None):
        """
        Train SVM model
        
        Args:
            X_train: Training features
            y_train: Training target
            params: Model parameters
            
        Returns:
            Trained model
        """
        if params is None:
            params = MODEL_PARAMS.get('svm', {})
        
        # Sample data if too large (SVM can be slow on large datasets)
        if len(X_train) > 10000:
            logger.info("Sampling data for SVM training (size > 10000)")
            sample_idx = np.random.choice(len(X_train), 10000, replace=False)
            X_train_sample = X_train.iloc[sample_idx]
            y_train_sample = y_train.iloc[sample_idx]
        else:
            X_train_sample = X_train
            y_train_sample = y_train
        
        model = SVC(**params, probability=True)
        model.fit(X_train_sample, y_train_sample)
        
        logger.info("SVM model trained")
        self.trained_models['svm'] = model
        return model
    
    def train_all_models(self, X_train, y_train, use_smote=True):
        """
        Train all models
        
        Args:
            X_train: Training features
            y_train: Training target
            use_smote: Whether to use SMOTE for balancing
            
        Returns:
            Dictionary of trained models
        """
        if use_smote:
            X_train, y_train = self.apply_smote(X_train, y_train)
        
        # Train all models
        self.train_random_forest(X_train, y_train)
        self.train_xgboost(X_train, y_train)
        self.train_lightgbm(X_train, y_train)
        # self.train_svm(X_train, y_train)  # Commented out due to potential slowness
        
        logger.info(f"Trained {len(self.trained_models)} models")
        return self.trained_models
    
    def evaluate_model(self, model, X_test, y_test, model_name='model'):
        """
        Evaluate a model
        
        Args:
            model: Trained model
            X_test: Test features
            y_test: Test target
            model_name: Name of the model
            
        Returns:
            Dictionary with evaluation metrics
        """
        y_pred = model.predict(X_test)
        y_pred_proba = model.predict_proba(X_test)[:, 1] if hasattr(model, 'predict_proba') else None
        
        metrics = {
            'classification_report': classification_report(y_test, y_pred, output_dict=True),
            'confusion_matrix': confusion_matrix(y_test, y_pred).tolist(),
        }
        
        if y_pred_proba is not None:
            metrics['roc_auc'] = roc_auc_score(y_test, y_pred_proba)
        
        logger.info(f"{model_name} - ROC AUC: {metrics.get('roc_auc', 'N/A')}")
        return metrics
    
    def get_feature_importance(self, model, feature_names, model_name='model'):
        """
        Get feature importance from model
        
        Args:
            model: Trained model
            feature_names: List of feature names
            model_name: Name of the model
            
        Returns:
            DataFrame with feature importance
        """
        if hasattr(model, 'feature_importances_'):
            importance = pd.DataFrame({
                'feature': feature_names,
                'importance': model.feature_importances_
            }).sort_values('importance', ascending=False)
            
            self.feature_importance[model_name] = importance
            return importance
        else:
            logger.warning(f"Model {model_name} does not support feature importance")
            return None
    
    def save_model(self, model, model_name, filename=None):
        """
        Save trained model
        
        Args:
            model: Trained model
            model_name: Name of the model
            filename: Output filename (auto-generated if None)
        """
        if filename is None:
            filename = f"{model_name}_model.pkl"
        
        filepath = MODELS_DIR / filename
        joblib.dump(model, filepath)
        logger.info(f"Model saved to {filepath}")
    
    def save_all_models(self):
        """Save all trained models"""
        for model_name, model in self.trained_models.items():
            self.save_model(model, model_name)
    
    def load_model(self, model_name, filename=None):
        """
        Load a trained model
        
        Args:
            model_name: Name of the model
            filename: Model filename (auto-generated if None)
            
        Returns:
            Loaded model
        """
        if filename is None:
            filename = f"{model_name}_model.pkl"
        
        filepath = MODELS_DIR / filename
        if filepath.exists():
            model = joblib.load(filepath)
            logger.info(f"Model loaded from {filepath}")
            return model
        else:
            logger.error(f"Model file not found: {filepath}")
            return None

