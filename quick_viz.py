"""
Quick visualization generator - creates essential charts in seconds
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

# Quick load
df = pd.read_csv(PROCESSED_DATA_DIR / "nuclear_sensors_processed.csv")
results_dir = RESULTS_DIR / "mining_results"
results_dir.mkdir(parents=True, exist_ok=True)

plt.style.use('default')
sns.set_palette("husl")

print("Generating charts...")

# 1. Correlation heatmap
try:
    cols = [c for c in df.columns if c not in ['risk_level', 'timestamp', 'event_id']][:10]
    plt.figure(figsize=(10, 8))
    sns.heatmap(df[cols].corr(), cmap='coolwarm', center=0, square=True, linewidths=0.5)
    plt.title('Correlation Heatmap', fontweight='bold')
    plt.tight_layout()
    plt.savefig(results_dir / "correlation_heatmap_key_sensors.png", dpi=100, bbox_inches='tight')
    plt.close()
    print("✓ Correlation heatmap")
except: pass

# 2. Risk distribution
try:
    plt.figure(figsize=(8, 8))
    df['risk_level'].value_counts().plot(kind='pie', autopct='%1.1f%%', startangle=90)
    plt.title('Risk Distribution', fontweight='bold')
    plt.ylabel('')
    plt.tight_layout()
    plt.savefig(results_dir / "risk_level_distribution.png", dpi=100, bbox_inches='tight')
    plt.close()
    print("✓ Risk distribution")
except: pass

# 3. Sump flow
try:
    plt.figure(figsize=(10, 6))
    if 'sump_flow' in df.columns:
        df.boxplot(column='sump_flow', by='risk_level', figsize=(10, 6))
        plt.title('Sump Flow by Risk', fontweight='bold')
        plt.suptitle('')
        plt.tight_layout()
        plt.savefig(results_dir / "sump_flow_by_risk.png", dpi=100, bbox_inches='tight')
        plt.close()
        print("✓ Sump flow plot")
except: pass

# 4. Feature distributions
try:
    cols = [c for c in df.columns if c not in ['risk_level', 'timestamp', 'event_id']][:6]
    fig, axes = plt.subplots(2, 3, figsize=(14, 8))
    axes = axes.flatten()
    for i, col in enumerate(cols):
        axes[i].hist(df[col], bins=30, color='steelblue', alpha=0.7)
        axes[i].set_title(col)
    plt.tight_layout()
    plt.savefig(results_dir / "key_feature_distributions.png", dpi=100, bbox_inches='tight')
    plt.close()
    print("✓ Feature distributions")
except: pass

# 5. Risk over time
try:
    plt.figure(figsize=(14, 5))
    risk_map = {'Normal': 0, 'Low Risk': 1, 'Medium Risk': 2, 'High Risk': 3}
    y = df['risk_level'].map(risk_map)
    plt.scatter(df.index[:2000], y[:2000], alpha=0.3, s=10)
    plt.title('Risk Levels Over Time', fontweight='bold')
    plt.xlabel('Time Index')
    plt.ylabel('Risk Level')
    plt.tight_layout()
    plt.savefig(results_dir / "risk_level_over_time.png", dpi=100, bbox_inches='tight')
    plt.close()
    print("✓ Risk over time")
except: pass

# 6. PCA plot
try:
    from sklearn.decomposition import PCA
    cols = [c for c in df.columns if c not in ['risk_level', 'timestamp', 'event_id']]
    X = df[cols].fillna(0)
    pca = PCA(n_components=2)
    pc = pca.fit_transform(X[:5000])
    
    plt.figure(figsize=(10, 8))
    risk_map = {'Normal': '#2ecc71', 'Low Risk': '#f1c40f', 'Medium Risk': '#e67e22', 'High Risk': '#e74c3c'}
    for risk in df['risk_level'].unique():
        mask = df['risk_level'].iloc[:5000] == risk
        plt.scatter(pc[mask, 0], pc[mask, 1], label=risk, alpha=0.6, s=20, color=risk_map.get(risk, 'gray'))
    plt.xlabel('PC1')
    plt.ylabel('PC2')
    plt.title('PCA Risk Levels (PC1 vs PC2)', fontweight='bold')
    plt.legend()
    plt.tight_layout()
    plt.savefig(results_dir / "pca_risk_levels.png", dpi=100, bbox_inches='tight')
    plt.close()
    print("✓ PCA plot")
except: pass

# 7. PCA variance
try:
    from sklearn.decomposition import PCA
    cols = [c for c in df.columns if c not in ['risk_level', 'timestamp', 'event_id']]
    X = df[cols].fillna(0)
    pca = PCA(n_components=10)
    pca.fit(X)
    
    plt.figure(figsize=(10, 6))
    plt.plot(range(1, 11), np.cumsum(pca.explained_variance_ratio_), marker='o', linewidth=2)
    plt.xlabel('Number of Components')
    plt.ylabel('Cumulative Explained Variance')
    plt.title('PCA Explained Variance', fontweight='bold')
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(results_dir / "pca_explained_variance.png", dpi=100, bbox_inches='tight')
    plt.close()
    print("✓ PCA variance")
except: pass

# 8. Feature importance (simple)
try:
    from sklearn.ensemble import RandomForestClassifier
    cols = [c for c in df.columns if c not in ['risk_level', 'timestamp', 'event_id']]
    X = df[cols].fillna(0)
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

# 9. Confusion Matrix
try:
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import confusion_matrix
    
    cols = [c for c in df.columns if c not in ['risk_level', 'timestamp', 'event_id']]
    X = df[cols].fillna(0)
    y = (df['risk_level'] == 'High Risk').astype(int)
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    rf = RandomForestClassifier(n_estimators=30, max_depth=8, random_state=42, n_jobs=-1)
    rf.fit(X_train, y_train)
    
    y_pred = rf.predict(X_test)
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
except Exception as e:
    print(f"✗ Confusion matrix: {e}")

# 10. ROC curve
try:
    from sklearn.metrics import roc_curve, auc
    
    y_pred_proba = rf.predict_proba(X_test)[:, 1]
    fpr, tpr, _ = roc_curve(y_test, y_pred_proba)
    roc_auc = auc(fpr, tpr)
    
    plt.figure(figsize=(8, 6))
    plt.plot(fpr, tpr, color='darkorange', lw=2, label=f'ROC (AUC = {roc_auc:.3f})')
    plt.plot([0, 1], [0, 1], color='navy', lw=2, linestyle='--')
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
except: pass

# 11. Accuracy comparison
try:
    from sklearn.metrics import accuracy_score
    
    accuracy = accuracy_score(y_test, y_pred)
    
    plt.figure(figsize=(8, 6))
    plt.bar(['Random Forest', 'Random'], [accuracy, 0.5], color=['steelblue', 'lightcoral'])
    plt.ylabel('Accuracy')
    plt.title('Classification Accuracy Comparison', fontweight='bold')
    plt.ylim([0, 1.0])
    for i, v in enumerate([accuracy, 0.5]):
        plt.text(i, v + 0.02, f'{v:.2%}', ha='center', fontweight='bold')
    plt.tight_layout()
    plt.savefig(results_dir / "classification_accuracy_comparison.png", dpi=100, bbox_inches='tight')
    plt.close()
    print("✓ Accuracy comparison")
except: pass

print(f"\nDone! Generated charts in: {results_dir}")
print(f"Total files: {len([f for f in os.listdir(results_dir) if f.endswith('.png')])}")
