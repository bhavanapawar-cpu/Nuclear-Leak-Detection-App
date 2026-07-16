"""
Generate all visualizations for the Nuclear Leak Detection System
This script generates all the analysis charts for the dashboard
"""

import pandas as pd
import numpy as np
import logging
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import confusion_matrix, roc_curve, auc

from src.preprocessing import DataLoader, DataCleaner, FeatureEngineer
from src.visualization import AdvancedVisualizer, Dashboard
from src.models import LeakDetector
from config import PROCESSED_DATA_DIR, RESULTS_DIR

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def load_and_prepare_data():
    """Load and prepare data for visualization"""
    try:
        # Load processed data
        df = pd.read_csv(PROCESSED_DATA_DIR / "nuclear_sensors_processed.csv")
        logger.info(f"Loaded data with shape {df.shape}")
        return df
    except FileNotFoundError:
        logger.error("Processed data not found. Run preprocess_transform.py first.")
        return None


def generate_core_visualizations(df):
    """Generate core data visualizations"""
    visualizer = AdvancedVisualizer()
    
    logger.info("Generating core visualizations...")
    
    # 1. Correlation Heatmap
    logger.info("Generating correlation heatmap...")
    visualizer.plot_correlation_heatmap(df)
    
    # 2. Risk Level Distribution
    logger.info("Generating risk level distribution...")
    visualizer.plot_risk_level_distribution(df)
    
    # 3. Sump Flow by Risk
    logger.info("Generating sump flow by risk chart...")
    visualizer.plot_sump_flow_by_risk(df)
    
    # 4. Radiation Over Time
    logger.info("Generating radiation over time chart...")
    visualizer.plot_radiation_over_time(df)
    
    # 5. Key Feature Distributions
    logger.info("Generating key feature distributions...")
    visualizer.plot_key_feature_distributions(df)
    
    # 6. PCA Visualizations
    logger.info("Generating PCA visualizations...")
    
    # Prepare features for PCA
    feature_columns = [col for col in df.columns if col not in ['risk_level', 'timestamp', 'event_id']]
    X = df[feature_columns].fillna(0)
    
    from sklearn.decomposition import PCA
    pca = PCA(n_components=10)
    pca_data = pca.fit_transform(X)
    df_pca = pd.DataFrame(pca_data, columns=[f'PC_{i+1}' for i in range(10)])
    df_pca['risk_level'] = df['risk_level'].values
    
    visualizer.plot_pca_risk_levels(df_pca)
    visualizer.plot_pca_explained_variance(pca, n_components=10)
    visualizer.plot_pca_feature_loadings(pca, feature_columns)
    visualizer.plot_pc1_over_time(df_pca)
    
    # 7. Risk Level Over Time
    logger.info("Generating risk level over time...")
    visualizer.plot_risk_level_over_time(df)
    
    # 8. Feature Correlation with Leaks
    logger.info("Generating feature correlation with leaks...")
    visualizer.plot_feature_correlation_with_leaks(df)
    
    logger.info("Core visualizations completed!")


def generate_model_visualizations(df):
    """Generate model evaluation visualizations"""
    visualizer = AdvancedVisualizer()
    
    logger.info("Generating model evaluation visualizations...")
    
    # Prepare data
    feature_columns = [col for col in df.columns if col not in ['risk_level', 'timestamp', 'event_id']]
    X = df[feature_columns].fillna(0)
    y = (df['risk_level'] == 'High Risk').astype(int)
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # 1. Train Random Forest
    logger.info("Training Random Forest...")
    rf_model = RandomForestClassifier(n_estimators=100, max_depth=20, random_state=42)
    rf_model.fit(X_train, y_train)
    y_pred_rf = rf_model.predict(X_test)
    y_pred_proba_rf = rf_model.predict_proba(X_test)[:, 1]
    
    # 2. Feature Importance
    logger.info("Generating feature importance plot...")
    importance_df = pd.DataFrame({
        'feature': feature_columns,
        'importance': rf_model.feature_importances_
    }).sort_values('importance', ascending=True)
    visualizer.plot_feature_importance_horizontal(importance_df)
    
    # 3. Confusion Matrix
    logger.info("Generating confusion matrix...")
    visualizer.plot_confusion_matrix_risk(y_test, y_pred_rf, 'Random Forest')
    
    # 4. Train Decision Tree for ROC
    logger.info("Training Decision Tree...")
    dt_model = DecisionTreeClassifier(max_depth=10, random_state=42)
    dt_model.fit(X_train, y_train)
    y_pred_proba_dt = dt_model.predict_proba(X_test)[:, 1]
    
    # 5. ROC Curve
    logger.info("Generating ROC curve...")
    visualizer.plot_roc_curve(y_test, y_pred_proba_dt, 'Decision Tree')
    
    # 6. Model Comparison
    logger.info("Generating model comparison plots...")
    
    # Classification accuracy comparison
    from sklearn.ensemble import GradientBoostingClassifier
    from sklearn.svm import SVC
    
    models_results = {}
    
    # Random Forest
    from sklearn.metrics import accuracy_score
    models_results['Random Forest'] = accuracy_score(y_test, y_pred_rf)
    
    # Decision Tree
    y_pred_dt = dt_model.predict(X_test)
    models_results['Decision Tree'] = accuracy_score(y_test, y_pred_dt)
    
    # Gradient Boosting
    gb_model = GradientBoostingClassifier(n_estimators=100, random_state=42)
    gb_model.fit(X_train, y_train)
    y_pred_gb = gb_model.predict(X_test)
    models_results['Gradient Boosting'] = accuracy_score(y_test, y_pred_gb)
    
    # SVM (simplified)
    svm_model = SVC(kernel='rbf', random_state=42)
    svm_model.fit(X_train, y_train)
    y_pred_svm = svm_model.predict(X_test)
    models_results['SVM'] = accuracy_score(y_test, y_pred_svm)
    
    # XGBoost
    try:
        from xgboost import XGBClassifier
        xgb_model = XGBClassifier(n_estimators=100, max_depth=6, random_state=42, verbose=0)
        xgb_model.fit(X_train, y_train)
        y_pred_xgb = xgb_model.predict(X_test)
        models_results['XGBoost'] = accuracy_score(y_test, y_pred_xgb)
    except Exception as e:
        logger.warning(f"XGBoost not available: {e}")
    
    visualizer.plot_classification_accuracy_comparison(models_results)
    
    # Regression R² comparison (using continuous risk score)
    from sklearn.linear_model import LinearRegression
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.metrics import r2_score
    
    # Create continuous target (risk score)
    risk_mapping = {'Normal': 0, 'Low Risk': 1, 'Medium Risk': 2, 'High Risk': 3}
    y_reg = df['risk_level'].map(risk_mapping).fillna(0)
    X_train_reg, X_test_reg, y_train_reg, y_test_reg = train_test_split(X, y_reg, test_size=0.2, random_state=42)
    
    regression_results = {}
    
    # Linear Regression
    lr_model = LinearRegression()
    lr_model.fit(X_train_reg, y_train_reg)
    y_pred_lr = lr_model.predict(X_test_reg)
    regression_results['Linear Regression'] = r2_score(y_test_reg, y_pred_lr)
    
    # Random Forest Regression
    rfr_model = RandomForestRegressor(n_estimators=100, random_state=42)
    rfr_model.fit(X_train_reg, y_train_reg)
    y_pred_rfr = rfr_model.predict(X_test_reg)
    regression_results['Random Forest'] = r2_score(y_test_reg, y_pred_rfr)
    
    # Gradient Boosting Regression
    from sklearn.ensemble import GradientBoostingRegressor
    gbr_model = GradientBoostingRegressor(n_estimators=100, random_state=42)
    gbr_model.fit(X_train_reg, y_train_reg)
    y_pred_gbr = gbr_model.predict(X_test_reg)
    regression_results['Gradient Boosting'] = r2_score(y_test_reg, y_pred_gbr)
    
    # SVM Regression
    from sklearn.svm import SVR
    svr_model = SVR(kernel='rbf')
    svr_model.fit(X_train_reg, y_train_reg)
    y_pred_svr = svr_model.predict(X_test_reg)
    regression_results['SVR'] = r2_score(y_test_reg, y_pred_svr)
    
    # XGBoost Regression
    try:
        from xgboost import XGBRegressor
        xgbr_model = XGBRegressor(n_estimators=100, random_state=42, verbose=0)
        xgbr_model.fit(X_train_reg, y_train_reg)
        y_pred_xgbr = xgbr_model.predict(X_test_reg)
        regression_results['XGBoost'] = r2_score(y_test_reg, y_pred_xgbr)
    except Exception as e:
        logger.warning(f"XGBoost Regression not available: {e}")
    
    visualizer.plot_regression_r2_comparison(regression_results)
    
    logger.info("Model evaluation visualizations completed!")


def main():
    """Main execution"""
    logger.info("=" * 80)
    logger.info("NUCLEAR LEAK DETECTION - VISUALIZATION GENERATION")
    logger.info("=" * 80)
    
    # Load data
    df = load_and_prepare_data()
    if df is None:
        logger.error("Failed to load data")
        return
    
    # Generate visualizations
    generate_core_visualizations(df)
    generate_model_visualizations(df)
    
    logger.info("=" * 80)
    logger.info("All visualizations generated successfully!")
    logger.info(f"Results saved to: {RESULTS_DIR / 'mining_results'}")
    logger.info("=" * 80)


if __name__ == "__main__":
    main()
