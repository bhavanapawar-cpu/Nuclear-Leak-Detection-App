"""
Main script for Nuclear Leak Detection System
"""
import pandas as pd
import numpy as np
import logging
from pathlib import Path

from src.preprocessing import DataLoader, DataCleaner, FeatureEngineer
from src.models import ModelTrainer, ModelEvaluator
from src.visualization import DataVisualizer
from config import *

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    """Main execution function"""
    logger.info("Starting Nuclear Leak Detection System")
    
    # Step 1: Load data
    logger.info("Step 1: Loading data...")
    loader = DataLoader()
    
    # Try to load existing data, otherwise generate sample data
    try:
        data = loader.load_csv("nuclear_plant_data.csv")
    except FileNotFoundError:
        logger.info("No existing data found. Generating sample data...")
        data = loader.generate_sample_data(n_samples=5000, leak_probability=0.15)
        loader.save_data("nuclear_plant_data.csv", data)
    
    logger.info(f"Data loaded: {data.shape}")
    
    # Step 2: Clean data
    logger.info("Step 2: Cleaning data...")
    cleaner = DataCleaner()
    data_cleaned = cleaner.clean(data, steps=['missing', 'outliers'])
    
    # Step 3: Feature engineering
    logger.info("Step 3: Engineering features...")
    feature_engineer = FeatureEngineer()
    data_features = feature_engineer.engineer_features(
        data_cleaned,
        steps=['time', 'lag', 'rolling', 'statistical', 'interaction']
    )
    
    # Save processed data
    loader.save_data("processed_data.csv", data_features)
    
    # Step 4: Train models
    logger.info("Step 4: Training models...")
    trainer = ModelTrainer()
    X_train, X_val, X_test, y_train, y_val, y_test = trainer.prepare_data(data_features)
    
    # Train all models
    models = trainer.train_all_models(X_train, y_train, use_smote=True)
    
    # Step 5: Evaluate models
    logger.info("Step 5: Evaluating models...")
    evaluator = ModelEvaluator()
    
    # Evaluate each model
    for model_name, model in models.items():
        evaluator.evaluate_model(model, X_test, y_test, model_name, save_plots=True)
    
    # Compare models
    comparison_df = evaluator.compare_models(models, X_test, y_test, save_plots=True)
    print("\nModel Comparison:")
    print(comparison_df)
    
    # Save results
    evaluator.save_results()
    
    # Step 6: Feature importance
    logger.info("Step 6: Analyzing feature importance...")
    feature_names = X_train.columns.tolist()
    for model_name, model in models.items():
        importance = trainer.get_feature_importance(model, feature_names, model_name)
        if importance is not None:
            # Save feature importance
            importance_path = RESULTS_DIR / f"{model_name}_feature_importance.csv"
            importance.to_csv(importance_path, index=False)
            logger.info(f"Feature importance saved to {importance_path}")
    
    # Step 7: Visualizations
    logger.info("Step 7: Creating visualizations...")
    visualizer = DataVisualizer()
    
    # Plot sensor timeseries
    visualizer.plot_sensor_timeseries(
        data_cleaned,
        save_path=RESULTS_DIR / "sensor_timeseries.png"
    )
    
    # Plot correlation matrix
    visualizer.plot_correlation_matrix(
        data_cleaned.select_dtypes(include=[np.number]),
        save_path=RESULTS_DIR / "correlation_matrix.png"
    )
    
    # Plot distributions
    visualizer.plot_distribution(
        data_cleaned,
        save_path=RESULTS_DIR / "distributions.png"
    )
    
    # Plot leak analysis
    if 'leak_detected' in data_cleaned.columns:
        visualizer.plot_leak_analysis(
            data_cleaned,
            save_path=RESULTS_DIR / "leak_analysis.png"
        )
    
    # Create interactive dashboard
    visualizer.create_interactive_dashboard(
        data_cleaned,
        save_path=RESULTS_DIR / "interactive_dashboard.html"
    )
    
    # Step 8: Save models
    logger.info("Step 8: Saving models...")
    trainer.save_all_models()
    
    logger.info("Nuclear Leak Detection System execution complete!")
    logger.info(f"Results saved to: {RESULTS_DIR}")
    logger.info(f"Models saved to: {MODELS_DIR}")


if __name__ == "__main__":
    main()

