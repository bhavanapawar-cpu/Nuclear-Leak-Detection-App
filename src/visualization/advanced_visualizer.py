"""
Advanced Visualization Module for Nuclear Leak Detection
Generates all required plots matching the project report specifications
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import logging
from sklearn.metrics import roc_curve, auc
from sklearn.decomposition import PCA
from config import RESULTS_DIR

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Set style
plt.style.use('default')
sns.set_palette("husl")


class AdvancedVisualizer:
    """Create advanced visualizations matching project requirements"""
    
    def __init__(self, results_dir=None):
        """Initialize visualizer"""
        self.results_dir = results_dir or RESULTS_DIR / "mining_results"
        self.results_dir.mkdir(parents=True, exist_ok=True)
    
    def plot_correlation_heatmap(self, df, key_sensors=None, save_path=None):
        """
        Plot correlation heatmap for key sensors
        
        Args:
            df: DataFrame with sensor data
            key_sensors: List of sensor names to include
            save_path: Path to save the plot
        """
        if key_sensors is None:
            # Default key sensors based on the image
            key_sensors = [
                'sump_flow', 'containment_radiation', 'particulate_radiation',
                'makeup_water_flow', 'primary_coolant_flow', 'reactor_level',
                'reactor_pressure', 'coolant_pressure', 'reactor_temperature',
                'coolant_inlet_temp', 'coolant_outlet_temp'
            ]
        
        # Find available sensors
        available_sensors = [s for s in key_sensors if s in df.columns]
        if len(available_sensors) < 2:
            logger.warning("Not enough sensors for correlation heatmap")
            return
        
        # Calculate correlation
        corr_matrix = df[available_sensors].corr()
        
        plt.figure(figsize=(12, 10))
        sns.heatmap(corr_matrix, annot=True, fmt='.2f', cmap='coolwarm', 
                   center=0, square=True, linewidths=1, cbar_kws={"shrink": 0.8},
                   vmin=-0.75, vmax=1.0)
        plt.title('Correlation Heatmap - Key Sensors', fontsize=14, fontweight='bold')
        plt.tight_layout()
        
        if save_path is None:
            save_path = self.results_dir / "correlation_heatmap_key_sensors.png"
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
        logger.info(f"Saved correlation heatmap to {save_path}")
    
    def plot_risk_level_distribution(self, df, save_path=None):
        """Plot risk level distribution as pie chart"""
        if 'risk_level' not in df.columns:
            logger.warning("Risk level column not found")
            return
        
        risk_counts = df['risk_level'].value_counts()
        
        # Map to standard labels
        label_map = {
            'Normal': 'Normal',
            'Low Risk': 'Low Risk',
            'Medium Risk': 'Medium Risk',
            'High Risk': 'High Risk'
        }
        
        colors = {'Normal': 'green', 'Low Risk': 'yellow', 
                 'Medium Risk': 'orange', 'High Risk': 'red'}
        
        fig, ax = plt.subplots(figsize=(8, 8))
        risk_counts.plot(kind='pie', autopct='%1.1f%%', colors=[colors.get(r, 'gray') for r in risk_counts.index],
                        startangle=90, ax=ax)
        ax.set_ylabel('')
        ax.set_title('Risk Level Distribution', fontsize=14, fontweight='bold')
        plt.tight_layout()
        
        if save_path is None:
            save_path = self.results_dir / "risk_level_distribution.png"
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
        logger.info(f"Saved risk level distribution to {save_path}")
    
    def plot_sump_flow_by_risk(self, df, save_path=None):
        """Plot sump flow box plot by risk level"""
        if 'risk_level' not in df.columns or 'sump_flow' not in df.columns:
            logger.warning("Required columns not found")
            return
        
        plt.figure(figsize=(10, 6))
        palette = {'Normal': 'green', 'Low Risk': 'yellow', 'Medium Risk': 'orange', 'High Risk': 'red'}
        sns.boxplot(data=df, x='risk_level', y='sump_flow', palette=palette)
        plt.title('Sump Flow by Risk Level', fontsize=14, fontweight='bold')
        plt.xlabel('Risk Level')
        plt.ylabel('Sump Flow (LPM)')
        plt.tight_layout()
        
        if save_path is None:
            save_path = self.results_dir / "sump_flow_by_risk_level.png"
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
        logger.info(f"Saved sump flow plot to {save_path}")
    
    def plot_radiation_over_time(self, df, events_df=None, save_path=None):
        """Plot radiation levels over time with leak events"""
        if 'timestamp' not in df.columns:
            logger.warning("Timestamp column not found")
            return
        
        rad_cols = [col for col in df.columns if 'radiation' in col.lower()]
        if not rad_cols:
            logger.warning("No radiation columns found")
            return
        
        # Use containment_radiation or first available
        rad_col = 'containment_radiation' if 'containment_radiation' in df.columns else rad_cols[0]
        
        plt.figure(figsize=(14, 6))
        plt.plot(df['timestamp'], df[rad_col], linewidth=1, alpha=0.7, label='Radiation Level')
        
        # Mark leak events
        if events_df is not None and 'start_time' in events_df.columns:
            leak_events = events_df[events_df['event_type'] == 'TRUE_LEAK']
            for _, event in leak_events.iterrows():
                event_time = pd.to_datetime(event['start_time'])
                if event_time in df['timestamp'].values:
                    idx = df[df['timestamp'] == event_time].index[0]
                    plt.scatter(event_time, df.loc[idx, rad_col], 
                              color='red', s=100, marker='o', zorder=5, label='Leak Events' if _ == leak_events.index[0] else '')
        
        plt.title('Radiation Levels Over Time', fontsize=14, fontweight='bold')
        plt.xlabel('Date')
        plt.ylabel('Radiation Level')
        plt.legend()
        plt.xticks(rotation=45)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        if save_path is None:
            save_path = self.results_dir / "radiation_levels_over_time.png"
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
        logger.info(f"Saved radiation plot to {save_path}")
    
    def plot_key_feature_distributions(self, df, save_path=None):
        """Plot histogram of key feature distributions"""
        key_features = ['sump_flow', 'radiation_index', 'hydraulic_imbalance_index']
        available_features = [f for f in key_features if f in df.columns]
        
        if not available_features:
            logger.warning("Key features not found")
            return
        
        plt.figure(figsize=(12, 6))
        for feature in available_features:
            # Standardize values for comparison
            standardized = (df[feature] - df[feature].mean()) / (df[feature].std() + 1e-8)
            plt.hist(standardized, bins=50, alpha=0.6, label=feature, edgecolor='black')
        
        plt.title('Key Feature Distributions', fontsize=14, fontweight='bold')
        plt.xlabel('Standardized Values')
        plt.ylabel('Frequency')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        if save_path is None:
            save_path = self.results_dir / "key_feature_distributions.png"
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
        logger.info(f"Saved feature distributions to {save_path}")
    
    def plot_pca_risk_levels(self, df, save_path=None):
        """Plot PCA scatter plot colored by risk level"""
        pca_cols = [col for col in df.columns if col.startswith('PC')]
        if len(pca_cols) < 2:
            logger.warning("Not enough PCA components found")
            return
        
        if 'risk_level' not in df.columns:
            logger.warning("Risk level column not found")
            return
        
        plt.figure(figsize=(10, 8))
        
        risk_levels = df['risk_level'].unique()
        colors = {'Normal': 'green', 'Low Risk': 'yellow', 
                 'Medium Risk': 'orange', 'High Risk': 'red'}
        
        for risk in risk_levels:
            mask = df['risk_level'] == risk
            plt.scatter(df.loc[mask, 'PC1'], df.loc[mask, 'PC2'], 
                       label=risk, alpha=0.6, s=10, c=colors.get(risk, 'gray'))
        
        plt.xlabel('PC1 (First Principal Component)')
        plt.ylabel('PC2 (Second Principal Component)')
        plt.title('PCA: PC1 vs PC2 by Risk Level', fontsize=14, fontweight='bold')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        if save_path is None:
            save_path = self.results_dir / "pca_risk_levels.png"
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
        logger.info(f"Saved PCA plot to {save_path}")
    
    def plot_pca_explained_variance(self, pca_model, n_components=10, save_path=None):
        """Plot PCA explained variance bar chart"""
        explained_var = pca_model.explained_variance_ratio_[:n_components]
        
        plt.figure(figsize=(10, 6))
        plt.bar(range(1, len(explained_var) + 1), explained_var, color='steelblue')
        plt.xlabel('Principal Component')
        plt.ylabel('Explained Variance Ratio')
        plt.title('PCA Explained Variance', fontsize=14, fontweight='bold')
        plt.xticks(range(1, len(explained_var) + 1))
        plt.grid(True, alpha=0.3, axis='y')
        plt.tight_layout()
        
        if save_path is None:
            save_path = self.results_dir / "pca_explained_variance.png"
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
        logger.info(f"Saved PCA variance plot to {save_path}")
    
    def plot_pca_feature_loadings(self, pca_model, feature_names, n_components=2, save_path=None):
        """Plot PCA feature loadings as biplot"""
        loadings = pca_model.components_[:n_components].T
        
        plt.figure(figsize=(12, 10))
        
        # Plot loadings as vectors
        for i, feature in enumerate(feature_names[:min(len(feature_names), 15)]):
            plt.arrow(0, 0, loadings[i, 0], loadings[i, 1], 
                     head_width=0.1, head_length=0.1, fc='blue', ec='blue', alpha=0.6)
            plt.text(loadings[i, 0]*1.1, loadings[i, 1]*1.1, feature, 
                    fontsize=8, ha='center', va='center')
        
        plt.xlabel('PC1 Loading')
        plt.ylabel('PC2 Loading')
        plt.title('PCA Feature Loadings', fontsize=14, fontweight='bold')
        plt.grid(True, alpha=0.3)
        plt.axhline(y=0, color='k', linestyle='--', linewidth=0.5)
        plt.axvline(x=0, color='k', linestyle='--', linewidth=0.5)
        plt.tight_layout()
        
        if save_path is None:
            save_path = self.results_dir / "pca_feature_loadings.png"
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
        logger.info(f"Saved PCA loadings plot to {save_path}")
    
    def plot_pc1_over_time(self, df, events_df=None, save_path=None):
        """Plot PC1 over time with leak events highlighted"""
        if 'PC1' not in df.columns or 'timestamp' not in df.columns:
            logger.warning("PC1 or timestamp column not found")
            return
        
        plt.figure(figsize=(14, 6))
        plt.plot(df['timestamp'], df['PC1'], linewidth=1, alpha=0.7, color='lightcoral', label='PC1 Score')
        
        # Highlight leak events
        if events_df is not None and 'start_time' in events_df.columns:
            leak_events = events_df[events_df['event_type'] == 'TRUE_LEAK']
            for _, event in leak_events.iterrows():
                event_time = pd.to_datetime(event['start_time'])
                if event_time in df['timestamp'].values:
                    idx = df[df['timestamp'] == event_time].index[0]
                    plt.scatter(event_time, df.loc[idx, 'PC1'], 
                              color='red', s=100, marker='o', zorder=5)
                    plt.axvline(event_time, color='red', linestyle='--', alpha=0.5, linewidth=1)
        
        plt.xlabel('Time')
        plt.ylabel('PC1 Score')
        plt.title('PC1 Over Time (Leak Events Highlighted)', fontsize=14, fontweight='bold')
        plt.xticks(rotation=45)
        plt.grid(True, alpha=0.3)
        plt.legend()
        plt.tight_layout()
        
        if save_path is None:
            save_path = self.results_dir / "pc1_over_time.png"
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
        logger.info(f"Saved PC1 time series to {save_path}")
    
    def plot_feature_importance_horizontal(self, importance_df, top_n=15, save_path=None):
        """Plot feature importance as horizontal bar chart"""
        top_features = importance_df.head(top_n)
        
        plt.figure(figsize=(10, 8))
        plt.barh(range(len(top_features)), top_features['importance'].values, color='pink')
        plt.yticks(range(len(top_features)), top_features['feature'].values)
        plt.xlabel('Importance')
        plt.title('Feature Importance - Random Forest', fontsize=14, fontweight='bold')
        plt.gca().invert_yaxis()
        plt.grid(True, alpha=0.3, axis='x')
        plt.tight_layout()
        
        if save_path is None:
            save_path = self.results_dir / "feature_importance_random_forest.png"
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
        logger.info(f"Saved feature importance to {save_path}")
    
    def plot_confusion_matrix_risk(self, y_true, y_pred, model_name='Random Forest', save_path=None):
        """Plot confusion matrix for risk level classification"""
        from sklearn.metrics import confusion_matrix
        
        cm = confusion_matrix(y_true, y_pred)
        labels = ['High Risk', 'Normal'] if len(np.unique(y_true)) == 2 else np.unique(y_true)
        
        plt.figure(figsize=(8, 6))
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                   xticklabels=labels, yticklabels=labels)
        plt.title(f'Confusion Matrix - {model_name}', fontsize=14, fontweight='bold')
        plt.ylabel('True Label')
        plt.xlabel('Predicted Label')
        plt.tight_layout()
        
        if save_path is None:
            save_path = self.results_dir / f"confusion_matrix_{model_name.lower().replace(' ', '_')}.png"
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
        logger.info(f"Saved confusion matrix to {save_path}")
    
    def plot_roc_curve(self, y_true, y_pred_proba, model_name='Decision Tree', save_path=None):
        """Plot ROC curve"""
        fpr, tpr, _ = roc_curve(y_true, y_pred_proba)
        roc_auc = auc(fpr, tpr)
        
        plt.figure(figsize=(8, 6))
        plt.plot(fpr, tpr, color='pink', lw=2, label=f'ROC AUC = {roc_auc:.3f}')
        plt.plot([0, 1], [0, 1], color='gray', lw=2, linestyle='--', label='Random Classifier')
        plt.xlim([0.0, 1.0])
        plt.ylim([0.0, 1.05])
        plt.xlabel('False Positive Rate')
        plt.ylabel('True Positive Rate')
        plt.title(f'ROC Curve - {model_name}', fontsize=14, fontweight='bold')
        plt.legend(loc="lower right")
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        if save_path is None:
            save_path = self.results_dir / f"roc_curve_{model_name.lower().replace(' ', '_')}.png"
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
        logger.info(f"Saved ROC curve to {save_path}")
    
    def plot_classification_accuracy_comparison(self, results_dict, save_path=None):
        """Plot classification accuracy comparison bar chart"""
        models = list(results_dict.keys())
        accuracies = [results_dict[m].get('accuracy', 0) for m in models]
        
        plt.figure(figsize=(10, 6))
        plt.bar(models, accuracies, color='steelblue')
        plt.ylabel('Accuracy')
        plt.title('Classification Accuracy Comparison', fontsize=14, fontweight='bold')
        plt.ylim([0, 1.1])
        plt.xticks(rotation=45, ha='right')
        plt.grid(True, alpha=0.3, axis='y')
        plt.tight_layout()
        
        if save_path is None:
            save_path = self.results_dir / "classification_accuracy_comparison.png"
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
        logger.info(f"Saved accuracy comparison to {save_path}")
    
    def plot_regression_r2_comparison(self, results_dict, save_path=None):
        """Plot regression R² comparison bar chart"""
        models = list(results_dict.keys())
        r2_scores = [results_dict[m].get('r2_score', 0) for m in models]
        
        plt.figure(figsize=(10, 6))
        plt.bar(models, r2_scores, color='steelblue')
        plt.ylabel('R² Score')
        plt.title('Regression R² Comparison', fontsize=14, fontweight='bold')
        plt.ylim([0, 1.1])
        plt.xticks(rotation=45, ha='right')
        plt.grid(True, alpha=0.3, axis='y')
        plt.tight_layout()
        
        if save_path is None:
            save_path = self.results_dir / "regression_r2_comparison.png"
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
        logger.info(f"Saved R² comparison to {save_path}")
    
    def plot_risk_level_over_time(self, df, save_path=None):
        """Plot risk level distribution over time as stacked area chart"""
        if 'timestamp' not in df.columns or 'risk_level' not in df.columns:
            logger.warning("Required columns not found")
            return
        
        df['date'] = pd.to_datetime(df['timestamp']).dt.date
        daily_risk = pd.crosstab(df['date'], df['risk_level'])
        
        plt.figure(figsize=(14, 6))
        colors = {'Normal': 'yellow', 'Low Risk': 'orange', 
                 'Medium Risk': 'red', 'High Risk': 'green'}
        daily_risk.plot(kind='area', stacked=True, color=[colors.get(c, 'gray') for c in daily_risk.columns], alpha=0.7)
        plt.title('Risk Level Distribution Over Time', fontsize=14, fontweight='bold')
        plt.xlabel('Date')
        plt.ylabel('Count')
        plt.legend(title='Risk Level')
        plt.xticks(rotation=45)
        plt.grid(True, alpha=0.3, axis='y')
        plt.tight_layout()
        
        if save_path is None:
            save_path = self.results_dir / "risk_level_distribution_over_time.png"
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
        logger.info(f"Saved risk level time series to {save_path}")
    
    def plot_feature_correlation_with_leaks(self, df, save_path=None):
        """Plot feature correlation with leak events"""
        if 'leak_detected' not in df.columns:
            logger.warning("Leak detected column not found")
            return
        
        feature_cols = [col for col in df.select_dtypes(include=[np.number]).columns
                       if col not in ['leak_detected', 'risk_level', 'leak_rate_lpm']]
        
        correlations = []
        for col in feature_cols[:10]:  # Top 10 features
            corr = abs(df[col].corr(df['leak_detected']))
            correlations.append({'feature': col, 'correlation': corr})
        
        corr_df = pd.DataFrame(correlations).sort_values('correlation')
        
        plt.figure(figsize=(10, 8))
        plt.barh(corr_df['feature'], corr_df['correlation'], color='steelblue')
        plt.xlabel('Absolute Correlation')
        plt.title('Feature Correlation with Leak Events', fontsize=14, fontweight='bold')
        plt.xlim([0, 1])
        plt.grid(True, alpha=0.3, axis='x')
        plt.tight_layout()
        
        if save_path is None:
            save_path = self.results_dir / "feature_correlation_with_leaks.png"
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
        logger.info(f"Saved feature correlation plot to {save_path}")
    
    def create_dashboard(self, df, events_df=None, save_path=None):
        """Create comprehensive dashboard with 6 plots"""
        fig = plt.figure(figsize=(20, 12))
        
        # 1. Correlation Heatmap
        ax1 = plt.subplot(2, 3, 1)
        key_sensors = [col for col in ['sump_flow', 'containment_radiation', 'particulate_radiation',
                                       'makeup_water_flow', 'primary_coolant_flow', 'reactor_level',
                                       'reactor_pressure', 'coolant_pressure', 'reactor_temperature',
                                       'coolant_inlet_temp', 'coolant_outlet_temp'] if col in df.columns]
        if len(key_sensors) >= 2:
            corr = df[key_sensors].corr()
            sns.heatmap(corr, annot=True, fmt='.2f', cmap='coolwarm', center=0, ax=ax1, cbar_kws={"shrink": 0.8})
            ax1.set_title('Correlation Heatmap - Key Sensors', fontweight='bold')
        
        # 2. Risk Level Distribution
        ax2 = plt.subplot(2, 3, 2)
        if 'risk_level' in df.columns:
            risk_counts = df['risk_level'].value_counts()
            colors = {'Normal': 'green', 'High Risk': 'red', 'Low Risk': 'yellow', 'Medium Risk': 'orange'}
            risk_counts.plot(kind='pie', autopct='%1.1f%%', ax=ax2, 
                           colors=[colors.get(r, 'gray') for r in risk_counts.index])
            ax2.set_ylabel('')
            ax2.set_title('Risk Level Distribution', fontweight='bold')
        
        # 3. Sump Flow by Risk Level
        ax3 = plt.subplot(2, 3, 3)
        if 'risk_level' in df.columns and 'sump_flow' in df.columns:
            sns.boxplot(data=df, x='risk_level', y='sump_flow', ax=ax3, 
                       palette={'Normal': 'green', 'High Risk': 'red'})
            ax3.set_title('Sump Flow by Risk Level', fontweight='bold')
        
        # 4. Radiation Over Time
        ax4 = plt.subplot(2, 3, 4)
        if 'timestamp' in df.columns:
            rad_col = 'containment_radiation' if 'containment_radiation' in df.columns else None
            if rad_col:
                ax4.plot(df['timestamp'], df[rad_col], linewidth=1, alpha=0.7)
                if events_df is not None:
                    leak_events = events_df[events_df['event_type'] == 'TRUE_LEAK']
                    for _, event in leak_events.iterrows():
                        event_time = pd.to_datetime(event['start_time'])
                        if event_time in df['timestamp'].values:
                            idx = df[df['timestamp'] == event_time].index[0]
                            ax4.scatter(event_time, df.loc[idx, rad_col], color='red', s=50, marker='o')
                ax4.set_title('Radiation Levels Over Time', fontweight='bold')
                ax4.tick_params(axis='x', rotation=45)
        
        # 5. Key Feature Distributions
        ax5 = plt.subplot(2, 3, 5)
        key_features = ['sump_flow', 'radiation_index', 'hydraulic_imbalance_index']
        available = [f for f in key_features if f in df.columns]
        for feature in available:
            standardized = (df[feature] - df[feature].mean()) / (df[feature].std() + 1e-8)
            ax5.hist(standardized, bins=30, alpha=0.6, label=feature, edgecolor='black')
        ax5.set_title('Key Feature Distributions', fontweight='bold')
        ax5.set_xlabel('Standardized Values')
        ax5.legend()
        
        # 6. PCA Scatter
        ax6 = plt.subplot(2, 3, 6)
        if 'PC1' in df.columns and 'PC2' in df.columns and 'risk_level' in df.columns:
            risk_levels = df['risk_level'].unique()
            colors = {'Normal': 'green', 'High Risk': 'red', 'Low Risk': 'yellow', 'Medium Risk': 'orange'}
            for risk in risk_levels:
                mask = df['risk_level'] == risk
                ax6.scatter(df.loc[mask, 'PC1'], df.loc[mask, 'PC2'], 
                           label=risk, alpha=0.6, s=10, c=colors.get(risk, 'gray'))
            ax6.set_xlabel('PC1')
            ax6.set_ylabel('PC2')
            ax6.set_title('PCA: PC1 vs PC2 by Risk Level', fontweight='bold')
            ax6.legend()
        
        plt.tight_layout()
        
        if save_path is None:
            save_path = self.results_dir / "comprehensive_dashboard.png"
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
        logger.info(f"Saved comprehensive dashboard to {save_path}")

