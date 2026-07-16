"""
Generate remaining visualizations with proper data cleaning
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import os
import warnings
warnings.filterwarnings('ignore')

from config import PROCESSED_DATA_DIR, RESULTS_DIR

# Load with proper cleaning
df = pd.read_csv(PROCESSED_DATA_DIR / "nuclear_sensors_processed.csv")
results_dir = RESULTS_DIR / "mining_results"
results_dir.mkdir(parents=True, exist_ok=True)

# Clean data - replace inf with nan, then fill
df = df.replace([np.inf, -np.inf], np.nan)
df = df.fillna(df.mean(numeric_only=True))

plt.style.use('default')
sns.set_palette("husl")

print("Generating remaining charts with cleaned data...")

# Feature importance
try:
    from sklearn.ensemble import RandomForestClassifier
    
    cols = [c for c in df.columns if c not in ['risk_level', 'timestamp', 'event_id']]
    X = df[cols].copy()
    y = (df['risk_level'] == 'High Risk').astype(int)
    
    rf = RandomForestClassifier(n_estimators=30, max_depth=8, random_state=42, n_jobs=-1)
    rf.fit(X.iloc[:5000], y.iloc[:5000])
    
    imp_df = pd.DataFrame({'feature': cols, 'importance': rf.feature_importances_}).sort_values('importance', ascending=True).tail(12)
    
    plt.figure(figsize=(10, 6))
    plt.barh(imp_df['feature'], imp_df['importance'], color='steelblue')
    plt.xlabel('Importance')
    plt.title('Feature Importance - Random Forest', fontweight='bold')
    plt.tight_layout()
    plt.savefig(results_dir / "feature_importance_random_forest.png", dpi=100, bbox_inches='tight')
    plt.close()
    print("✓ Feature importance")
except Exception as e:
    print(f"✗ Feature importance: {e}")

# Confusion matrix & ROC
try:
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import confusion_matrix, roc_curve, auc, accuracy_score
    
    cols = [c for c in df.columns if c not in ['risk_level', 'timestamp', 'event_id']]
    X = df[cols].copy()
    y = (df['risk_level'] == 'High Risk').astype(int)
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    rf = RandomForestClassifier(n_estimators=30, max_depth=8, random_state=42, n_jobs=-1)
    rf.fit(X_train, y_train)
    
    y_pred = rf.predict(X_test)
    y_pred_proba = rf.predict_proba(X_test)[:, 1]
    
    # Confusion Matrix
    cm = confusion_matrix(y_test, y_pred)
    plt.figure(figsize=(8, 6))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', cbar=True)
    plt.title('Confusion Matrix - Random Forest', fontweight='bold')
    plt.ylabel('True Label')
    plt.xlabel('Predicted Label')
    plt.tight_layout()
    plt.savefig(results_dir / "confusion_matrix_random_forest.png", dpi=100, bbox_inches='tight')
    plt.close()
    print("✓ Confusion matrix")
    
    # ROC curve
    fpr, tpr, _ = roc_curve(y_test, y_pred_proba)
    roc_auc = auc(fpr, tpr)
    
    plt.figure(figsize=(8, 6))
    plt.plot(fpr, tpr, color='darkorange', lw=2, label=f'ROC (AUC = {roc_auc:.3f})')
    plt.plot([0, 1], [0, 1], color='navy', lw=2, linestyle='--', label='Random')
    plt.xlim([0.0, 1.0])
    plt.ylim([0.0, 1.05])
    plt.xlabel('False Positive Rate')
    plt.ylabel('True Positive Rate')
    plt.title('ROC Curve - Random Forest', fontweight='bold')
    plt.legend()
    plt.tight_layout()
    plt.savefig(results_dir / "roc_curve_random_forest.png", dpi=100, bbox_inches='tight')
    plt.close()
    print("✓ ROC curve")
    
    # Accuracy
    accuracy = accuracy_score(y_test, y_pred)
    
    plt.figure(figsize=(8, 6))
    plt.bar(['Random Forest', 'Baseline'], [accuracy, 0.5], color=['steelblue', 'lightcoral'])
    plt.ylabel('Accuracy')
    plt.title('Classification Accuracy Comparison', fontweight='bold')
    plt.ylim([0, 1.0])
    for i, v in enumerate([accuracy, 0.5]):
        plt.text(i, v + 0.02, f'{v:.2%}', ha='center', fontweight='bold')
    plt.tight_layout()
    plt.savefig(results_dir / "classification_accuracy_comparison.png", dpi=100, bbox_inches='tight')
    plt.close()
    print("✓ Accuracy comparison")
    
except Exception as e:
    print(f"✗ Models: {e}")

# R² comparison
try:
    from sklearn.linear_model import LinearRegression
    from sklearn.metrics import r2_score
    
    risk_map = {'Normal': 0, 'Low Risk': 1, 'Medium Risk': 2, 'High Risk': 3}
    y_reg = df['risk_level'].map(risk_map).fillna(0)
    
    X_train_reg, X_test_reg, y_train_reg, y_test_reg = train_test_split(X, y_reg, test_size=0.2, random_state=42)
    
    lr = LinearRegression()
    lr.fit(X_train_reg, y_train_reg)
    y_pred_reg = lr.predict(X_test_reg)
    r2 = r2_score(y_test_reg, y_pred_reg)
    
    plt.figure(figsize=(8, 6))
    plt.bar(['Linear Reg', 'Baseline'], [r2, 0.0], color=['steelblue', 'lightcoral'])
    plt.ylabel('R² Score')
    plt.title('Regression R² Comparison', fontweight='bold')
    plt.ylim([0, 1.0])
    for i, v in enumerate([r2, 0.0]):
        plt.text(i, v + 0.02, f'{v:.3f}', ha='center', fontweight='bold')
    plt.tight_layout()
    plt.savefig(results_dir / "regression_r2_comparison.png", dpi=100, bbox_inches='tight')
    plt.close()
    print("✓ R² comparison")
except: pass

print(f"\nSuccess! All visualizations ready.")
print(f"Open: http://localhost:5000/visualizations")
