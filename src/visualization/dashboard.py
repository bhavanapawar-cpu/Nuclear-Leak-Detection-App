"""
Dashboard for nuclear leak detection
"""
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Dashboard:
    """Create interactive dashboard"""
    
    def __init__(self):
        """Initialize Dashboard"""
        pass
    
    def create_main_dashboard(self, data, predictions=None):
        """
        Create main monitoring dashboard
        
        Args:
            data: Sensor data DataFrame
            predictions: Prediction results (optional)
            
        Returns:
            Plotly figure
        """
        sensor_cols = ['temperature', 'pressure', 'radiation', 'flow_rate', 'vibration']
        sensor_cols = [col for col in sensor_cols if col in data.columns]
        
        n_sensors = len(sensor_cols)
        fig = make_subplots(
            rows=n_sensors, cols=1,
            subplot_titles=[col.replace('_', ' ').title() for col in sensor_cols],
            vertical_spacing=0.05
        )
        
        time_col = data.index if 'timestamp' not in data.columns else data['timestamp']
        
        for idx, col in enumerate(sensor_cols, 1):
            fig.add_trace(
                go.Scatter(
                    x=time_col,
                    y=data[col],
                    mode='lines',
                    name=col.replace('_', ' ').title(),
                    line=dict(width=2)
                ),
                row=idx, col=1
            )
            
            # Add leak indicators if predictions available
            if predictions is not None and 'leak_detected' in predictions:
                leak_indices = data.index[predictions['leak_detected']]
                if len(leak_indices) > 0:
                    fig.add_trace(
                        go.Scatter(
                            x=time_col[leak_indices],
                            y=data[col].iloc[leak_indices],
                            mode='markers',
                            name='Leak Detected',
                            marker=dict(color='red', size=10, symbol='x')
                        ),
                        row=idx, col=1
                    )
        
        fig.update_layout(
            title='Nuclear Plant Leak Detection Dashboard',
            height=200 * n_sensors,
            showlegend=True
        )
        
        return fig

