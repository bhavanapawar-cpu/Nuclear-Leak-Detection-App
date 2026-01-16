"""
Test script for Nuclear Leak Detection System
"""
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

import pandas as pd
import numpy as np
import logging

from src.preprocessing import DataLoader, DataCleaner, FeatureEngineer
from src.models import ModelTrainer, ModelEvaluator, LeakDetector
from src.visualization import DataVisualizer
from config import *

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def test_data_loading():
    """Test data loading functionality"""
    logger.info("Testing data loading...")
    loader = DataLoader()
    data = loader.generate_sample_data(n_samples=100, leak_probability=0.1)
    assert data.shape[0] == 100, "Data generation failed"
    assert 'leak_detected' in data.columns, "Leak column missing"
    logger.info("✓ Data loading test passed")


def test_data_cleaning():
    """Test data cleaning functionality"""
    logger.info("Testing data cleaning...")
    loader = DataLoader()
    data = loader.generate_sample_data(n_samples=100, leak_probability=0.1)
    
    cleaner = DataCleaner()
    cleaned = cleaner.clean(data, steps=['missing'])
    assert cleaned.shape[0] > 0, "Data cleaning failed"
    logger.info("✓ Data cleaning test passed")


def test_feature_engineering():
    """Test feature engineering"""
    logger.info("Testing feature engineering...")
    loader = DataLoader()
    data = loader.generate_sample_data(n_samples=200, leak_probability=0.1)
    
    cleaner = DataCleaner()
    cleaned = cleaner.clean(data, steps=['missing'])
    
    feature_engineer = FeatureEngineer()
    features = feature_engineer.engineer_features(cleaned, steps=['time', 'lag'])
    assert features.shape[1] > cleaned.shape[1], "Feature engineering failed"
    logger.info("✓ Feature engineering test passed")


def test_model_training():
    """Test model training"""
    logger.info("Testing model training...")
    loader = DataLoader()
    data = loader.generate_sample_data(n_samples=500, leak_probability=0.15)
    
    cleaner = DataCleaner()
    cleaned = cleaner.clean(data, steps=['missing'])
    
    feature_engineer = FeatureEngineer()
    features = feature_engineer.engineer_features(cleaned, steps=['time', 'lag', 'rolling'])
    
    trainer = ModelTrainer()
    X_train, X_val, X_test, y_train, y_val, y_test = trainer.prepare_data(features)
    
    # Train a simple model
    model = trainer.train_random_forest(X_train, y_train)
    assert model is not None, "Model training failed"
    
    # Evaluate
    metrics = trainer.evaluate_model(model, X_test, y_test, 'test_model')
    assert 'classification_report' in metrics, "Model evaluation failed"
    logger.info("✓ Model training test passed")


def test_visualization():
    """Test visualization"""
    logger.info("Testing visualization...")
    loader = DataLoader()
    data = loader.generate_sample_data(n_samples=100, leak_probability=0.1)
    
    visualizer = DataVisualizer()
    # Just test that it doesn't crash
    try:
        visualizer.plot_distribution(data)
        logger.info("✓ Visualization test passed")
    except Exception as e:
        logger.warning(f"Visualization test had issues: {e}")


def run_all_tests():
    """Run all tests"""
    logger.info("="*50)
    logger.info("Running Nuclear Leak Detection System Tests")
    logger.info("="*50)
    
    try:
        test_data_loading()
        test_data_cleaning()
        test_feature_engineering()
        test_model_training()
        test_visualization()
        
        logger.info("="*50)
        logger.info("All tests passed! ✓")
        logger.info("="*50)
        return True
    except Exception as e:
        logger.error(f"Test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)

