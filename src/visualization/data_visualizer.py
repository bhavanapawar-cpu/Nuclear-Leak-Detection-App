"""
Data visualization utilities
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.graph_objects as go
import plotly.express as px
from pathlib import Path
import logging
from config import RESULTS_DIR

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Set style
try:
    plt.style.use('seaborn-v0_8-darkgrid')
except OSError:
    try:
        plt.style.use('seaborn-darkgrid')
    except OSError:
        plt.style.use('default')
sns.set_palette("husl")


class DataVisualizer:
    """Create visualizations for nuclear plant data"""
    
    def __init__(self):
        """Initialize DataVisualizer"""
        self.figures = []
        
    def plot_sensor_timeseries(self, data, sensor_cols=None, save_path=None):
        """
        Plot time series for sensors
        
        Args:
            data: DataFrame with sensor data
            sensor_cols: List of sensor columns to plot
            save_path: Path to save the plot
        """
        if sensor_cols is None:
            sensor_cols = ['temperature', 'pressure', 'radiation', 'flow_rate', 'vibration']
            sensor_cols = [col for col in sensor_cols if col in data.columns]
        
        n_sensors = len(sensor_cols)
        fig, axes = plt.subplots(n_sensors, 1, figsize=(15, 4*n_sensors))
        
        if n_sensors == 1:
            axes = [axes]
        
        time_col = 'timestamp' if 'timestamp' in data.columns else data.index
        
        for idx, col in enumerate(sensor_cols):
            axes[idx].plot(data[time_col], data[col], linewidth=1.5)
            axes[idx].set_title(f'{col.replace("_", " ").title()} Over Time')
            axes[idx].set_ylabel(col.replace("_", " ").title())
            axes[idx].grid(True, alpha=0.3)
        
        axes[-1].set_xlabel('Time')
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            logger.info(f"Timeseries plot saved to {save_path}")
        else:
            plt.show()
        plt.close()
    
    def plot_correlation_matrix(self, data, save_path=None):
        """
        Plot correlation matrix
        
        Args:
            data: DataFrame with numeric data
            save_path: Path to save the plot
        """
        numeric_data = data.select_dtypes(include=[np.number])
        corr_matrix = numeric_data.corr()
        
        plt.figure(figsize=(12, 10))
        sns.heatmap(corr_matrix, annot=True, fmt='.2f', cmap='coolwarm', 
                   center=0, square=True, linewidths=1, cbar_kws={"shrink": 0.8})
        plt.title('Correlation Matrix of Sensor Data')
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            logger.info(f"Correlation matrix saved to {save_path}")
        else:
            plt.show()
        plt.close()
    
    def plot_distribution(self, data, columns=None, save_path=None):
        """
        Plot distribution of sensor values
        
        Args:
            data: DataFrame with sensor data
            columns: Columns to plot
            save_path: Path to save the plot
        """
        if columns is None:
            columns = ['temperature', 'pressure', 'radiation', 'flow_rate', 'vibration']
            columns = [col for col in columns if col in data.columns]
        
        n_cols = len(columns)
        n_rows = (n_cols + 2) // 3
        fig, axes = plt.subplots(n_rows, 3, figsize=(15, 5*n_rows))
        axes = axes.flatten() if n_rows > 1 else [axes] if n_cols == 1 else axes
        
        for idx, col in enumerate(columns):
            axes[idx].hist(data[col], bins=50, edgecolor='black', alpha=0.7)
            axes[idx].set_title(f'Distribution of {col.replace("_", " ").title()}')
            axes[idx].set_xlabel(col.replace("_", " ").title())
            axes[idx].set_ylabel('Frequency')
            axes[idx].grid(True, alpha=0.3)
        
        # Hide unused subplots
        for idx in range(len(columns), len(axes)):
            axes[idx].axis('off')
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            logger.info(f"Distribution plot saved to {save_path}")
        else:
            plt.show()
        plt.close()
    
    def plot_leak_analysis(self, data, leak_col='leak_detected', save_path=None):
        """
        Plot analysis of leak vs non-leak data
        
        Args:
            data: DataFrame with leak labels
            leak_col: Name of leak column
            save_path: Path to save the plot
        """
        if leak_col not in data.columns:
            logger.warning(f"Leak column '{leak_col}' not found")
            return
        
        sensor_cols = ['temperature', 'pressure', 'radiation', 'flow_rate', 'vibration']
        sensor_cols = [col for col in sensor_cols if col in data.columns]
        
        n_sensors = len(sensor_cols)
        fig, axes = plt.subplots(1, n_sensors, figsize=(5*n_sensors, 5))
        
        if n_sensors == 1:
            axes = [axes]
        
        for idx, col in enumerate(sensor_cols):
            leak_data = data[data[leak_col] == 1][col]
            no_leak_data = data[data[leak_col] == 0][col]
            
            axes[idx].hist([no_leak_data, leak_data], bins=30, 
                          label=['No Leak', 'Leak'], alpha=0.7, edgecolor='black')
            axes[idx].set_title(f'{col.replace("_", " ").title()} - Leak vs No Leak')
            axes[idx].set_xlabel(col.replace("_", " ").title())
            axes[idx].set_ylabel('Frequency')
            axes[idx].legend()
            axes[idx].grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            logger.info(f"Leak analysis plot saved to {save_path}")
        else:
            plt.show()
        plt.close()
    
    def plot_feature_importance(self, importance_df, top_n=20, save_path=None):
        """
        Plot feature importance
        
        Args:
            importance_df: DataFrame with feature importance
            top_n: Number of top features to show
            save_path: Path to save the plot
        """
        top_features = importance_df.head(top_n)
        
        plt.figure(figsize=(10, 8))
        plt.barh(range(len(top_features)), top_features['importance'].values)
        plt.yticks(range(len(top_features)), top_features['feature'].values)
        plt.xlabel('Importance')
        plt.title(f'Top {top_n} Feature Importance')
        plt.gca().invert_yaxis()
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            logger.info(f"Feature importance plot saved to {save_path}")
        else:
            plt.show()
        plt.close()
    
    def create_interactive_dashboard(self, data, save_path=None):
        """
        Create interactive Plotly dashboard
        
        Args:
            data: DataFrame with sensor data
            save_path: Path to save HTML file
        """
        sensor_cols = ['temperature', 'pressure', 'radiation', 'flow_rate', 'vibration']
        sensor_cols = [col for col in sensor_cols if col in data.columns]
        
        fig = go.Figure()
        
        for col in sensor_cols:
            fig.add_trace(go.Scatter(
                x=data.index if 'timestamp' not in data.columns else data['timestamp'],
                y=data[col],
                mode='lines',
                name=col.replace('_', ' ').title()
            ))
        
        fig.update_layout(
            title='Nuclear Plant Sensor Data Dashboard',
            xaxis_title='Time',
            yaxis_title='Sensor Value',
            hovermode='x unified',
            height=600
        )
        
        if save_path:
            fig.write_html(save_path)
            logger.info(f"Interactive dashboard saved to {save_path}")
        else:
            fig.show()
        
        return fig

