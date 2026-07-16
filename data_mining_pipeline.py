"""
Complete Data Mining Pipeline for Nuclear Leak Detection
Classification, Regression, and Association Rule Mining
"""
import pandas as pd
import numpy as np
from pathlib import Path
import logging
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.linear_model import LogisticRegression, Ridge, LinearRegression
from sklearn.svm import SVC
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, confusion_matrix, classification_report,
    r2_score, mean_squared_error, mean_absolute_error
)
from sklearn.preprocessing import LabelEncoder
from mlxtend.frequent_patterns import apriori, association_rules
from mlxtend.preprocessing import TransactionEncoder
import joblib
from config import PROCESSED_DATA_DIR, MODELS_DIR, RESULTS_DIR, RAW_DATA_DIR
from src.visualization.advanced_visualizer import AdvancedVisualizer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

np.random.seed(42)

# Create results subdirectory
MINING_RESULTS_DIR = RESULTS_DIR / "mining_results"
MINING_RESULTS_DIR.mkdir(parents=True, exist_ok=True)


def load_processed_data():
    """Load processed data"""
    processed_file = PROCESSED_DATA_DIR / "nuclear_sensors_processed.csv"
    
    if not processed_file.exists():
        raise FileNotFoundError(f"Processed data not found: {processed_file}. Run preprocess_transform.py first.")
    
    df = pd.read_csv(processed_file)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    # Handle infinite and extreme values
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    for col in numeric_cols:
        # Replace inf with nan
        df[col] = df[col].replace([np.inf, -np.inf], np.nan)
        # Fill any remaining nan with median
        if df[col].isna().any():
            median_val = df[col].median()
            df[col] = df[col].fillna(median_val)
        # Cap extreme values to prevent overflow
        q99 = df[col].quantile(0.99)
        q1 = df[col].quantile(0.01)
        df[col] = df[col].clip(lower=q1, upper=q99)
    
    logger.info(f"Loaded processed data: {df.shape}")
    return df


def load_events_data():
    """Load events table if available"""
    events_file = RAW_DATA_DIR / "nuclear_events_table.csv"
    if events_file.exists():
        events_df = pd.read_csv(events_file)
        events_df['start_time'] = pd.to_datetime(events_df['start_time'])
        events_df['end_time'] = pd.to_datetime(events_df['end_time'])
        return events_df
    return None


def prepare_classification_data(df, task='binary'):
    """
    Prepare data for classification tasks
    
    Args:
        df: Processed DataFrame
        task: 'binary' for leak detection, 'multiclass' for risk level
    """
    # Select features (exclude target columns)
    feature_cols = [col for col in df.select_dtypes(include=[np.number]).columns
                   if col not in ['leak_detected', 'risk_level', 'leak_rate_lpm']]
    
    # Create a copy of features and clean them
    X_df = df[feature_cols].copy()
    
    # Handle infinite and extreme values in features
    for col in X_df.columns:
        # Replace inf with nan
        X_df[col] = X_df[col].replace([np.inf, -np.inf], np.nan)
        # Fill any remaining nan with median
        if X_df[col].isna().any():
            median_val = X_df[col].median()
            X_df[col] = X_df[col].fillna(median_val)
        # Cap extreme values to prevent overflow
        q99 = X_df[col].quantile(0.99)
        q1 = X_df[col].quantile(0.01)
        X_df[col] = X_df[col].clip(lower=q1, upper=q99)
    
    X = X_df.values
    
    if task == 'binary':
        y = df['leak_detected'].values
    elif task == 'multiclass':
        le = LabelEncoder()
        y = le.fit_transform(df['risk_level'].values)
        return X, y, le, feature_cols
    
    return X, y, feature_cols


def prepare_regression_data(df):
    """Prepare data for regression task (leak rate prediction)"""
    feature_cols = [col for col in df.select_dtypes(include=[np.number]).columns
                   if col not in ['leak_detected', 'risk_level', 'leak_rate_lpm']]
    
    X = df[feature_cols].values
    y = df['leak_rate_lpm'].values
    
    return X, y, feature_cols


def train_classification_models(X, y, task_name='binary'):
    """Train all classification models"""
    logger.info(f"Training classification models for {task_name} task...")
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    models = {}
    results = {}
    
    # 1. Decision Tree
    logger.info("Training Decision Tree...")
    dt = DecisionTreeClassifier(max_depth=20, random_state=42)
    dt.fit(X_train, y_train)
    models['Decision Tree'] = dt
    
    # 2. Random Forest
    logger.info("Training Random Forest...")
    rf = RandomForestClassifier(n_estimators=100, max_depth=20, random_state=42)
    rf.fit(X_train, y_train)
    models['Random Forest'] = rf
    
    # 3. Logistic Regression
    logger.info("Training Logistic Regression...")
    lr = LogisticRegression(max_iter=1000, random_state=42)
    lr.fit(X_train, y_train)
    models['Logistic Regression'] = lr
    
    # 4. SVM
    logger.info("Training SVM...")
    # Sample for SVM if dataset is large
    if len(X_train) > 10000:
        sample_idx = np.random.choice(len(X_train), 10000, replace=False)
        X_train_svm = X_train[sample_idx]
        y_train_svm = y_train[sample_idx]
    else:
        X_train_svm = X_train
        y_train_svm = y_train
    
    svm = SVC(kernel='rbf', probability=True, random_state=42)
    svm.fit(X_train_svm, y_train_svm)
    models['SVM'] = svm
    
    # 5. KNN
    logger.info("Training KNN...")
    knn = KNeighborsClassifier(n_neighbors=5)
    knn.fit(X_train, y_train)
    models['KNN'] = knn
    
    # Evaluate all models
    for name, model in models.items():
        y_pred = model.predict(X_test)
        y_pred_proba = model.predict_proba(X_test)[:, 1] if hasattr(model, 'predict_proba') else None
        
        results[name] = {
            'accuracy': accuracy_score(y_test, y_pred),
            'precision': precision_score(y_test, y_pred, average='weighted', zero_division=0),
            'recall': recall_score(y_test, y_pred, average='weighted', zero_division=0),
            'f1_score': f1_score(y_test, y_pred, average='weighted', zero_division=0),
        }
        
        if y_pred_proba is not None:
            results[name]['roc_auc'] = roc_auc_score(y_test, y_pred_proba)
        
        # Cross-validation
        cv_scores = cross_val_score(model, X_train, y_train, cv=5, scoring='accuracy')
        results[name]['cv_mean'] = cv_scores.mean()
        results[name]['cv_std'] = cv_scores.std()
    
    # Save models
    for name, model in models.items():
        model_file = MODELS_DIR / f"{task_name}_{name.lower().replace(' ', '_')}_model.pkl"
        joblib.dump(model, model_file)
    
    return models, results, X_test, y_test


def train_regression_models(X, y):
    """Train regression models for leak rate prediction"""
    logger.info("Training regression models...")
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    models = {}
    results = {}
    
    # 1. Linear Regression
    logger.info("Training Linear Regression...")
    lr = LinearRegression()
    lr.fit(X_train, y_train)
    models['Linear Regression'] = lr
    
    # 2. Ridge Regression
    logger.info("Training Ridge Regression...")
    ridge = Ridge(alpha=1.0, random_state=42)
    ridge.fit(X_train, y_train)
    models['Ridge Regression'] = ridge
    
    # 3. Random Forest Regression
    logger.info("Training Random Forest Regression...")
    rf_reg = RandomForestRegressor(n_estimators=100, max_depth=20, random_state=42)
    rf_reg.fit(X_train, y_train)
    models['Random Forest Regression'] = rf_reg
    
    # Evaluate all models
    for name, model in models.items():
        y_pred = model.predict(X_test)
        
        results[name] = {
            'r2_score': r2_score(y_test, y_pred),
            'rmse': np.sqrt(mean_squared_error(y_test, y_pred)),
            'mae': mean_absolute_error(y_test, y_pred),
        }
        
        # Cross-validation
        cv_scores = cross_val_score(model, X_train, y_train, cv=5, scoring='r2')
        results[name]['cv_mean'] = cv_scores.mean()
        results[name]['cv_std'] = cv_scores.std()
    
    # Save models
    for name, model in models.items():
        model_file = MODELS_DIR / f"regression_{name.lower().replace(' ', '_')}_model.pkl"
        joblib.dump(model, model_file)
    
    return models, results, X_test, y_test


def association_rule_mining(df, min_support=0.01, min_lift=1.1):
    """Perform association rule mining using Apriori algorithm"""
    logger.info("Performing association rule mining...")
    
    # Create binary features for high-risk periods
    df_binary = df.copy()
    
    # Binarize continuous features
    numeric_cols = df_binary.select_dtypes(include=[np.number]).columns.tolist()
    exclude_cols = ['leak_detected', 'risk_level', 'leak_rate_lpm']
    numeric_cols = [col for col in numeric_cols if col not in exclude_cols]
    
    # Convert to binary (high/low based on median)
    for col in numeric_cols[:10]:  # Use top 10 features
        median_val = df_binary[col].median()
        df_binary[f'{col}_high'] = (df_binary[col] > median_val).astype(int)
    
    # Add risk level as binary
    df_binary['high_risk'] = (df_binary['risk_level'].isin(['High Risk', 'Medium Risk'])).astype(int)
    df_binary['leak'] = df_binary['leak_detected']
    
    # Select binary columns
    binary_cols = [col for col in df_binary.columns if col.endswith('_high') or col in ['high_risk', 'leak']]
    df_transactions = df_binary[binary_cols]
    
    # Convert to transaction format
    transactions = []
    for idx, row in df_transactions.iterrows():
        transaction = [col for col in binary_cols if row[col] == 1]
        if len(transaction) > 0:
            transactions.append(transaction)
    
    # Apply Apriori
    te = TransactionEncoder()
    te_ary = te.fit(transactions).transform(transactions)
    df_encoded = pd.DataFrame(te_ary, columns=te.columns_)
    
    # Find frequent itemsets
    frequent_itemsets = apriori(df_encoded, min_support=min_support, use_colnames=True)
    
    if len(frequent_itemsets) > 0:
        # Generate association rules
        rules = association_rules(frequent_itemsets, metric="lift", min_threshold=min_lift)
        
        # Filter rules with high confidence
        rules = rules[rules['confidence'] > 0.5]
        
        logger.info(f"Found {len(rules)} association rules with lift > {min_lift}")
        
        # Save rules
        rules_file = MINING_RESULTS_DIR / "association_rules.csv"
        rules.to_csv(rules_file, index=False)
        logger.info(f"Saved association rules to {rules_file}")
        
        return rules
    else:
        logger.warning("No frequent itemsets found")
        return pd.DataFrame()


def plot_confusion_matrix(y_true, y_pred, model_name, save_path):
    """Plot confusion matrix"""
    cm = confusion_matrix(y_true, y_pred)
    
    plt.figure(figsize=(8, 6))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
               xticklabels=['No Leak', 'Leak'],
               yticklabels=['No Leak', 'Leak'])
    plt.title(f'Confusion Matrix - {model_name}')
    plt.ylabel('True Label')
    plt.xlabel('Predicted Label')
    plt.tight_layout()
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.close()


def plot_model_comparison(results_dict, task_name, save_path):
    """Plot model comparison"""
    df_results = pd.DataFrame(results_dict).T
    
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    
    metrics = ['accuracy', 'precision', 'recall', 'f1_score']
    for idx, metric in enumerate(metrics):
        if metric in df_results.columns:
            ax = axes[idx // 2, idx % 2]
            df_results[metric].plot(kind='bar', ax=ax, color='steelblue')
            ax.set_title(f'{metric.replace("_", " ").title()} Comparison')
            ax.set_ylabel(metric.replace("_", " ").title())
            ax.set_xticklabels(ax.get_xticklabels(), rotation=45, ha='right')
            ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.close()


def plot_regression_results(y_true, y_pred, model_name, save_path):
    """Plot regression results"""
    plt.figure(figsize=(10, 6))
    plt.scatter(y_true, y_pred, alpha=0.5)
    plt.plot([y_true.min(), y_true.max()], [y_true.min(), y_true.max()], 'r--', lw=2)
    plt.xlabel('Actual Leak Rate (LPM)')
    plt.ylabel('Predicted Leak Rate (LPM)')
    plt.title(f'Regression Results - {model_name}')
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.close()


def plot_pca_results(df, save_path):
    """Plot PCA results if PCA components exist"""
    pca_cols = [col for col in df.columns if col.startswith('PC')]
    if len(pca_cols) >= 2:
        plt.figure(figsize=(10, 8))
        
        # Color by risk level
        risk_levels = df['risk_level'].unique()
        colors = {'Normal': 'green', 'Low Risk': 'yellow', 'Medium Risk': 'orange', 'High Risk': 'red'}
        
        for risk in risk_levels:
            mask = df['risk_level'] == risk
            plt.scatter(df.loc[mask, 'PC1'], df.loc[mask, 'PC2'], 
                       label=risk, alpha=0.6, s=10, c=colors.get(risk, 'gray'))
        
        plt.xlabel('First Principal Component')
        plt.ylabel('Second Principal Component')
        plt.title('PCA Visualization - Risk Level Clusters')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()


def plot_feature_importance(model, feature_names, model_name, save_path):
    """Plot feature importance"""
    if hasattr(model, 'feature_importances_'):
        importance = pd.DataFrame({
            'feature': feature_names,
            'importance': model.feature_importances_
        }).sort_values('importance', ascending=False).head(20)
        
        plt.figure(figsize=(10, 8))
        plt.barh(range(len(importance)), importance['importance'].values)
        plt.yticks(range(len(importance)), importance['feature'].values)
        plt.xlabel('Importance')
        plt.title(f'Top 20 Feature Importance - {model_name}')
        plt.gca().invert_yaxis()
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()


def main():
    """Main data mining pipeline"""
    logger.info("Starting data mining pipeline...")
    
    # Load processed data
    df = load_processed_data()
    
    # ========== TASK 1: Binary Classification (Leak Detection) ==========
    logger.info("\n" + "="*60)
    logger.info("TASK 1: Binary Classification - Leak Detection")
    logger.info("="*60)
    
    X_binary, y_binary, feature_cols = prepare_classification_data(df, task='binary')
    models_binary, results_binary, X_test_binary, y_test_binary = train_classification_models(
        X_binary, y_binary, task_name='binary'
    )
    
    # Print results
    print("\nBinary Classification Results:")
    print(pd.DataFrame(results_binary).T)
    
    # Save results
    results_df = pd.DataFrame(results_binary).T
    results_df.to_csv(MINING_RESULTS_DIR / "binary_classification_results.csv")
    
    # Plot confusion matrix for best model (keep original function call)
    best_model_name = max(results_binary, key=lambda x: results_binary[x].get('roc_auc', 0))
    best_model = models_binary[best_model_name]
    y_pred_best = best_model.predict(X_test_binary)
    plot_confusion_matrix(y_test_binary, y_pred_best, best_model_name, 
                         MINING_RESULTS_DIR / "binary_confusion_matrix.png")
    
    # Store for later use in advanced visualizations
    feature_cols_binary = feature_cols
    
    # Plot model comparison
    plot_model_comparison(results_binary, 'binary', 
                         MINING_RESULTS_DIR / "binary_model_comparison.png")
    
    # Feature importance
    if hasattr(best_model, 'feature_importances_'):
        plot_feature_importance(best_model, feature_cols, best_model_name,
                               MINING_RESULTS_DIR / "binary_feature_importance.png")
    
    # ========== TASK 2: Multi-class Classification (Risk Level) ==========
    logger.info("\n" + "="*60)
    logger.info("TASK 2: Multi-class Classification - Risk Level")
    logger.info("="*60)
    
    X_multi, y_multi, le, feature_cols = prepare_classification_data(df, task='multiclass')
    models_multi, results_multi, X_test_multi, y_test_multi = train_classification_models(
        X_multi, y_multi, task_name='multiclass'
    )
    
    # Print results
    print("\nMulti-class Classification Results:")
    print(pd.DataFrame(results_multi).T)
    
    # Save results
    results_df = pd.DataFrame(results_multi).T
    results_df.to_csv(MINING_RESULTS_DIR / "multiclass_classification_results.csv")
    
    # Plot model comparison
    plot_model_comparison(results_multi, 'multiclass',
                         MINING_RESULTS_DIR / "multiclass_model_comparison.png")
    
    # ========== TASK 3: Regression (Leak Rate) ==========
    logger.info("\n" + "="*60)
    logger.info("TASK 3: Regression - Leak Rate Prediction")
    logger.info("="*60)
    
    X_reg, y_reg, feature_cols = prepare_regression_data(df)
    models_reg, results_reg, X_test_reg, y_test_reg = train_regression_models(X_reg, y_reg)
    
    # Print results
    print("\nRegression Results:")
    print(pd.DataFrame(results_reg).T)
    
    # Save results
    results_df = pd.DataFrame(results_reg).T
    results_df.to_csv(MINING_RESULTS_DIR / "regression_results.csv")
    
    # Plot regression results for best model
    best_reg_model_name = max(results_reg, key=lambda x: results_reg[x]['r2_score'])
    best_reg_model = models_reg[best_reg_model_name]
    y_pred_reg = best_reg_model.predict(X_test_reg)
    plot_regression_results(y_test_reg, y_pred_reg, best_reg_model_name,
                           MINING_RESULTS_DIR / "regression_scatter.png")
    
    # Feature importance for regression
    if hasattr(best_reg_model, 'feature_importances_'):
        plot_feature_importance(best_reg_model, feature_cols, best_reg_model_name,
                               MINING_RESULTS_DIR / "regression_feature_importance.png")
    
    # ========== TASK 4: Association Rule Mining ==========
    logger.info("\n" + "="*60)
    logger.info("TASK 4: Association Rule Mining")
    logger.info("="*60)
    
    rules = association_rule_mining(df, min_support=0.01, min_lift=1.1)
    if len(rules) > 0:
        print(f"\nTop 10 Association Rules:")
        print(rules.head(10)[['antecedents', 'consequents', 'support', 'confidence', 'lift']])
    
    # ========== Advanced Visualizations ==========
    logger.info("\n" + "="*60)
    logger.info("Creating Advanced Visualizations")
    logger.info("="*60)
    
    # Initialize advanced visualizer
    visualizer = AdvancedVisualizer(results_dir=MINING_RESULTS_DIR)
    
    # Load events data for visualization
    events_df = load_events_data()
    
    # Load PCA model for loadings plot
    import joblib
    pca_model = None
    feature_names_for_pca = None
    try:
        pca_model = joblib.load(PROCESSED_DATA_DIR / "pca_model.pkl")
        # Get feature names from processed data (exclude non-feature columns)
        all_feature_cols = [col for col in df.select_dtypes(include=[np.number]).columns
                           if col not in ['leak_detected', 'risk_level', 'leak_rate_lpm', 'timestamp']]
        # Remove PCA components from feature names
        feature_names_for_pca = [col for col in all_feature_cols if not col.startswith('PC')]
    except Exception as e:
        logger.warning(f"Could not load PCA model for loadings plot: {e}")
    
    # 1. Comprehensive Dashboard (6 plots)
    logger.info("Creating comprehensive dashboard...")
    visualizer.create_dashboard(df, events_df)
    
    # 2. Individual plots
    logger.info("Creating correlation heatmap...")
    visualizer.plot_correlation_heatmap(df)
    
    logger.info("Creating risk level distribution...")
    visualizer.plot_risk_level_distribution(df)
    
    logger.info("Creating sump flow by risk level...")
    visualizer.plot_sump_flow_by_risk(df)
    
    logger.info("Creating radiation over time...")
    visualizer.plot_radiation_over_time(df, events_df)
    
    logger.info("Creating key feature distributions...")
    visualizer.plot_key_feature_distributions(df)
    
    logger.info("Creating PCA risk levels plot...")
    visualizer.plot_pca_risk_levels(df)
    
    # PCA Analysis plots
    if pca_model is not None:
        logger.info("Creating PCA explained variance...")
        visualizer.plot_pca_explained_variance(pca_model, n_components=10)
        
        if feature_names_for_pca and len(feature_names_for_pca) > 0:
            logger.info("Creating PCA feature loadings...")
            # Use first n features that match PCA dimensions
            n_features = min(len(feature_names_for_pca), pca_model.n_features_in_)
            visualizer.plot_pca_feature_loadings(pca_model, feature_names_for_pca[:n_features])
    
    logger.info("Creating PC1 over time...")
    visualizer.plot_pc1_over_time(df, events_df)
    
    # Feature importance for Random Forest
    if 'Random Forest' in models_binary:
        logger.info("Creating feature importance plot...")
        rf_model = models_binary['Random Forest']
        if hasattr(rf_model, 'feature_importances_'):
            importance_df = pd.DataFrame({
                'feature': feature_cols_binary,
                'importance': rf_model.feature_importances_
            }).sort_values('importance', ascending=False)
            visualizer.plot_feature_importance_horizontal(importance_df)
    
    # Confusion matrix for Random Forest
    if 'Random Forest' in models_binary:
        logger.info("Creating confusion matrix...")
        rf_model = models_binary['Random Forest']
        y_pred_rf = rf_model.predict(X_test_binary)
        visualizer.plot_confusion_matrix_risk(y_test_binary, y_pred_rf, 'Random Forest')
    
    # ROC Curve for Decision Tree
    if 'Decision Tree' in models_binary:
        logger.info("Creating ROC curve...")
        dt_model = models_binary['Decision Tree']
        if hasattr(dt_model, 'predict_proba'):
            y_pred_proba_dt = dt_model.predict_proba(X_test_binary)[:, 1]
            visualizer.plot_roc_curve(y_test_binary, y_pred_proba_dt, 'Decision Tree')
    
    # Model comparison plots
    logger.info("Creating classification accuracy comparison...")
    visualizer.plot_classification_accuracy_comparison(results_binary)
    
    logger.info("Creating regression R² comparison...")
    visualizer.plot_regression_r2_comparison(results_reg)
    
    logger.info("Creating risk level distribution over time...")
    visualizer.plot_risk_level_over_time(df)
    
    logger.info("Creating feature correlation with leaks...")
    visualizer.plot_feature_correlation_with_leaks(df)
    
    # Original PCA visualization
    plot_pca_results(df, MINING_RESULTS_DIR / "pca_visualization.png")
    
    # ========== Summary ==========
    print("\n" + "="*60)
    print("DATA MINING PIPELINE SUMMARY")
    print("="*60)
    print(f"\nDataset: {df.shape[0]} samples, {df.shape[1]} features")
    print(f"\nBinary Classification - Best Model: {best_model_name}")
    print(f"  Accuracy: {results_binary[best_model_name]['accuracy']:.4f}")
    print(f"  ROC-AUC: {results_binary[best_model_name].get('roc_auc', 'N/A')}")
    print(f"\nMulti-class Classification - Best Model: {max(results_multi, key=lambda x: results_multi[x]['accuracy'])}")
    print(f"\nRegression - Best Model: {best_reg_model_name}")
    print(f"  R² Score: {results_reg[best_reg_model_name]['r2_score']:.4f}")
    print(f"  RMSE: {results_reg[best_reg_model_name]['rmse']:.4f}")
    print(f"\nAssociation Rules: {len(rules)} rules found")
    print(f"\nResults saved to: {MINING_RESULTS_DIR}")
    print("="*60)


if __name__ == "__main__":
    main()

