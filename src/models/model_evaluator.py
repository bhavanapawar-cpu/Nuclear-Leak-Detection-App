"""
Model evaluation utilities
"""
import pandas as pd
import numpy as np
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, roc_curve, precision_recall_curve,
    confusion_matrix, classification_report
)
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import logging
from config import RESULTS_DIR

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ModelEvaluator:
    """Evaluate machine learning models"""
    
    def __init__(self):
        """Initialize ModelEvaluator"""
        self.results = {}
        
    def calculate_metrics(self, y_true, y_pred, y_pred_proba=None):
        """
        Calculate evaluation metrics
        
        Args:
            y_true: True labels
            y_pred: Predicted labels
            y_pred_proba: Predicted probabilities
            
        Returns:
            Dictionary of metrics
        """
        metrics = {
            'accuracy': accuracy_score(y_true, y_pred),
            'precision': precision_score(y_true, y_pred, zero_division=0),
            'recall': recall_score(y_true, y_pred, zero_division=0),
            'f1_score': f1_score(y_true, y_pred, zero_division=0),
        }
        
        if y_pred_proba is not None:
            metrics['roc_auc'] = roc_auc_score(y_true, y_pred_proba)
        
        return metrics
    
    def plot_confusion_matrix(self, y_true, y_pred, model_name='Model', save_path=None):
        """
        Plot confusion matrix
        
        Args:
            y_true: True labels
            y_pred: Predicted labels
            model_name: Name of the model
            save_path: Path to save the plot
        """
        cm = confusion_matrix(y_true, y_pred)
        
        plt.figure(figsize=(8, 6))
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                   xticklabels=['No Leak', 'Leak'],
                   yticklabels=['No Leak', 'Leak'])
        plt.title(f'Confusion Matrix - {model_name}')
        plt.ylabel('True Label')
        plt.xlabel('Predicted Label')
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            logger.info(f"Confusion matrix saved to {save_path}")
        else:
            plt.show()
        plt.close()
    
    def plot_roc_curve(self, y_true, y_pred_proba, model_name='Model', save_path=None):
        """
        Plot ROC curve
        
        Args:
            y_true: True labels
            y_pred_proba: Predicted probabilities
            model_name: Name of the model
            save_path: Path to save the plot
        """
        fpr, tpr, _ = roc_curve(y_true, y_pred_proba)
        roc_auc = roc_auc_score(y_true, y_pred_proba)
        
        plt.figure(figsize=(8, 6))
        plt.plot(fpr, tpr, label=f'{model_name} (AUC = {roc_auc:.2f})')
        plt.plot([0, 1], [0, 1], 'k--', label='Random')
        plt.xlim([0.0, 1.0])
        plt.ylim([0.0, 1.05])
        plt.xlabel('False Positive Rate')
        plt.ylabel('True Positive Rate')
        plt.title(f'ROC Curve - {model_name}')
        plt.legend(loc="lower right")
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            logger.info(f"ROC curve saved to {save_path}")
        else:
            plt.show()
        plt.close()
    
    def plot_precision_recall_curve(self, y_true, y_pred_proba, model_name='Model', save_path=None):
        """
        Plot Precision-Recall curve
        
        Args:
            y_true: True labels
            y_pred_proba: Predicted probabilities
            model_name: Name of the model
            save_path: Path to save the plot
        """
        precision, recall, _ = precision_recall_curve(y_true, y_pred_proba)
        
        plt.figure(figsize=(8, 6))
        plt.plot(recall, precision, label=model_name)
        plt.xlabel('Recall')
        plt.ylabel('Precision')
        plt.title(f'Precision-Recall Curve - {model_name}')
        plt.legend()
        plt.grid(True)
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            logger.info(f"Precision-Recall curve saved to {save_path}")
        else:
            plt.show()
        plt.close()
    
    def evaluate_model(self, model, X_test, y_test, model_name='Model', save_plots=True):
        """
        Comprehensive model evaluation
        
        Args:
            model: Trained model
            X_test: Test features
            y_test: Test target
            model_name: Name of the model
            save_plots: Whether to save plots
            
        Returns:
            Dictionary with evaluation results
        """
        y_pred = model.predict(X_test)
        y_pred_proba = model.predict_proba(X_test)[:, 1] if hasattr(model, 'predict_proba') else None
        
        # Calculate metrics
        metrics = self.calculate_metrics(y_test, y_pred, y_pred_proba)
        
        # Classification report
        report = classification_report(y_test, y_pred, output_dict=True)
        
        results = {
            'model_name': model_name,
            'metrics': metrics,
            'classification_report': report,
            'confusion_matrix': confusion_matrix(y_test, y_pred).tolist(),
        }
        
        # Generate plots
        if save_plots:
            results_dir = RESULTS_DIR / model_name.lower().replace(' ', '_')
            results_dir.mkdir(parents=True, exist_ok=True)
            
            self.plot_confusion_matrix(
                y_test, y_pred, model_name,
                save_path=results_dir / 'confusion_matrix.png'
            )
            
            if y_pred_proba is not None:
                self.plot_roc_curve(
                    y_test, y_pred_proba, model_name,
                    save_path=results_dir / 'roc_curve.png'
                )
                self.plot_precision_recall_curve(
                    y_test, y_pred_proba, model_name,
                    save_path=results_dir / 'precision_recall_curve.png'
                )
        
        self.results[model_name] = results
        logger.info(f"Evaluation complete for {model_name}")
        logger.info(f"Metrics: {metrics}")
        
        return results
    
    def compare_models(self, models_dict, X_test, y_test, save_plots=True):
        """
        Compare multiple models
        
        Args:
            models_dict: Dictionary of {model_name: model}
            X_test: Test features
            y_test: Test target
            save_plots: Whether to save comparison plots
            
        Returns:
            DataFrame with comparison results
        """
        comparison_results = []
        
        for model_name, model in models_dict.items():
            results = self.evaluate_model(model, X_test, y_test, model_name, save_plots=False)
            comparison_results.append({
                'Model': model_name,
                'Accuracy': results['metrics']['accuracy'],
                'Precision': results['metrics']['precision'],
                'Recall': results['metrics']['recall'],
                'F1 Score': results['metrics']['f1_score'],
                'ROC AUC': results['metrics'].get('roc_auc', None),
            })
        
        comparison_df = pd.DataFrame(comparison_results)
        
        if save_plots:
            # Plot comparison
            fig, axes = plt.subplots(2, 2, figsize=(15, 12))
            
            metrics_to_plot = ['Accuracy', 'Precision', 'Recall', 'F1 Score']
            for idx, metric in enumerate(metrics_to_plot):
                ax = axes[idx // 2, idx % 2]
                comparison_df.plot(x='Model', y=metric, kind='bar', ax=ax, legend=False)
                ax.set_title(f'{metric} Comparison')
                ax.set_ylabel(metric)
                ax.set_xticklabels(ax.get_xticklabels(), rotation=45, ha='right')
            
            plt.tight_layout()
            save_path = RESULTS_DIR / 'model_comparison.png'
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            logger.info(f"Model comparison plot saved to {save_path}")
            plt.close()
        
        return comparison_df
    
    def save_results(self, filename='evaluation_results.csv'):
        """
        Save evaluation results to CSV
        
        Args:
            filename: Output filename
        """
        if not self.results:
            logger.warning("No results to save")
            return
        
        results_list = []
        for model_name, results in self.results.items():
            row = {'Model': model_name}
            row.update(results['metrics'])
            results_list.append(row)
        
        df = pd.DataFrame(results_list)
        filepath = RESULTS_DIR / filename
        df.to_csv(filepath, index=False)
        logger.info(f"Results saved to {filepath}")

