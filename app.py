"""
Flask web application for Nuclear Leak Detection System
"""
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import pandas as pd
import numpy as np
import logging
import json
from pathlib import Path
import plotly
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from src.preprocessing import DataLoader, DataCleaner, FeatureEngineer
from src.models import LeakDetector
from src.visualization import Dashboard
from config import FLASK_CONFIG

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FallbackLeakDetector:
    """Fallback leak detector when trained models are not available"""
    
    def predict_single(self, data):
        """Simple rule-based leak detection"""
        # Simple threshold-based detection
        leak_probability = 0.0
        
        # Temperature check
        if data.get('temperature', 0) > 250:
            leak_probability += 0.3
        if data.get('temperature', 0) > 300:
            leak_probability += 0.4
        
        # Pressure check
        if data.get('pressure', 0) > 60:
            leak_probability += 0.2
        if data.get('pressure', 0) > 80:
            leak_probability += 0.3
        
        # Radiation check
        if data.get('radiation', 0) > 200:
            leak_probability += 0.2
        if data.get('radiation', 0) > 500:
            leak_probability += 0.4
        
        # Flow rate check
        if data.get('flow_rate', 0) < 10:
            leak_probability += 0.1
        
        # Vibration check
        if data.get('vibration', 0) > 15:
            leak_probability += 0.1
        
        # Cap at 1.0
        leak_probability = min(leak_probability, 1.0)
        
        leak_detected = leak_probability > 0.5
        
        return {
            'leak_detected': leak_detected,
            'leak_probability': leak_probability,
            'confidence': 'medium' if leak_probability > 0.3 else 'low'
        }
    
    def predict(self, data):
        """Predict for multiple samples"""
        if isinstance(data, pd.DataFrame):
            results = []
            for _, row in data.iterrows():
                result = self.predict_single(row.to_dict())
                results.append(result)
            return {
                'predictions': [r['leak_detected'] for r in results],
                'probabilities': [r['leak_probability'] for r in results]
            }
        return {'predictions': [], 'probabilities': []}

app = Flask(__name__)
CORS(app)

# Initialize components
detector = None
dashboard = Dashboard()
alerts_history = []

def initialize_detector():
    """Initialize leak detector with trained model"""
    global detector
    try:
        detector = LeakDetector(model_name='random_forest')
        logger.info("Leak detector initialized")
    except Exception as e:
        logger.warning(f"Could not load trained model: {str(e)}")
        logger.info("Creating fallback detector...")
        detector = FallbackLeakDetector()
        logger.info("Fallback detector initialized")

def get_severity_level(sensor_data):
    """Determine severity level based on sensor readings"""
    severity = "NORMAL"
    alerts = []

    # Temperature thresholds
    if sensor_data.get('temperature', 0) > 300:
        severity = "CRITICAL"
        alerts.append("CRITICAL: Temperature exceeds safe limit (>300°C)")
    elif sensor_data.get('temperature', 0) > 250:
        severity = max(severity, "HIGH", key=lambda x: ["NORMAL", "LOW", "MEDIUM", "HIGH", "CRITICAL"].index(x))
        alerts.append("HIGH: Temperature elevated (>250°C)")

    # Pressure thresholds
    if sensor_data.get('pressure', 0) > 80:
        severity = "CRITICAL"
        alerts.append("CRITICAL: Pressure exceeds safe limit (>80 bar)")
    elif sensor_data.get('pressure', 0) > 60:
        severity = max(severity, "HIGH", key=lambda x: ["NORMAL", "LOW", "MEDIUM", "HIGH", "CRITICAL"].index(x))
        alerts.append("HIGH: Pressure elevated (>60 bar)")

    # Radiation thresholds
    if sensor_data.get('radiation', 0) > 500:
        severity = "CRITICAL"
        alerts.append("CRITICAL: Radiation levels dangerous (>500 mSv)")
    elif sensor_data.get('radiation', 0) > 200:
        severity = max(severity, "HIGH", key=lambda x: ["NORMAL", "LOW", "MEDIUM", "HIGH", "CRITICAL"].index(x))
        alerts.append("HIGH: Radiation levels elevated (>200 mSv)")

    # Flow rate anomalies
    if sensor_data.get('flow_rate', 0) < 10:
        severity = max(severity, "MEDIUM", key=lambda x: ["NORMAL", "LOW", "MEDIUM", "HIGH", "CRITICAL"].index(x))
        alerts.append("MEDIUM: Flow rate critically low (<10 L/min)")

    # Vibration thresholds
    if sensor_data.get('vibration', 0) > 15:
        severity = max(severity, "MEDIUM", key=lambda x: ["NORMAL", "LOW", "MEDIUM", "HIGH", "CRITICAL"].index(x))
        alerts.append("MEDIUM: Vibration levels high (>15 mm/s)")

    return severity, alerts

def add_alert(severity, message, sensor_data):
    """Add alert to history"""
    alert = {
        'timestamp': pd.Timestamp.now().isoformat(),
        'severity': severity,
        'message': message,
        'sensor_data': sensor_data
    }
    alerts_history.append(alert)

    # Keep only last 50 alerts
    if len(alerts_history) > 50:
        alerts_history.pop(0)

    return alert

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('index.html')

@app.route('/api/predict', methods=['POST'])
def predict():
    """API endpoint for leak prediction"""
    if detector is None:
        return jsonify({'error': 'Model not loaded'}), 500
    
    try:
        data = request.json
        
        # Convert to DataFrame
        if isinstance(data, dict):
            df = pd.DataFrame([data])
        elif isinstance(data, list):
            df = pd.DataFrame(data)
        else:
            return jsonify({'error': 'Invalid data format'}), 400
        
        # Preprocess data (simplified - in production, use full pipeline)
        # For now, assume data is already in correct format
        
        # Get predictions
        results = detector.predict(df)
        
        response = {
            'predictions': results['predictions'].tolist(),
            'probabilities': results['probabilities'].tolist() if results['probabilities'] is not None else None,
            'leak_detected': results['leak_detected'].tolist()
        }
        
        return jsonify(response)
    
    except Exception as e:
        logger.error(f"Prediction error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/predict/single', methods=['POST'])
def predict_single():
    """API endpoint for single sample prediction"""
    if detector is None:
        return jsonify({'error': 'Model not loaded'}), 500
    
    try:
        data = request.json
        result = detector.predict_single(data)
        return jsonify(result)
    
    except Exception as e:
        logger.error(f"Prediction error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'model_loaded': detector is not None
    })

@app.route('/api/alerts', methods=['GET'])
def get_alerts():
    """Get current alerts"""
    try:
        # Get latest sensor data
        loader = DataLoader()
        data = loader.generate_sample_data(n_samples=1, leak_probability=0.1)
        latest_data = data.iloc[-1].to_dict()

        # Check for alerts
        severity, alert_messages = get_severity_level(latest_data)

        # Add alerts to history if any
        for message in alert_messages:
            add_alert(severity, message, latest_data)

        # Predict leak probability
        leak_prob = 0.0
        if detector:
            try:
                result = detector.predict_single(latest_data)
                leak_prob = result.get('leak_probability', 0.0)
                if result.get('leak_detected', False):
                    severity = "CRITICAL"
                    add_alert("CRITICAL", f"LEAK DETECTED: Probability {(leak_prob * 100):.1f}%", latest_data)
            except:
                pass

        return jsonify({
            'current_severity': severity,
            'alerts': alert_messages,
            'leak_probability': leak_prob,
            'sensor_data': latest_data,
            'alerts_history': alerts_history[-10:]  # Last 10 alerts
        })

    except Exception as e:
        logger.error(f"Error getting alerts: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/charts/sensor-trends', methods=['GET'])
def get_sensor_trends():
    """Get sensor trends chart"""
    try:
        loader = DataLoader()
        data = loader.generate_sample_data(n_samples=100, leak_probability=0.1)

        # Create time series chart
        fig = make_subplots(
            rows=3, cols=2,
            subplot_titles=['Temperature (°C)', 'Pressure (bar)', 'Radiation (mSv)',
                          'Flow Rate (L/min)', 'Vibration (mm/s)', 'Leak Probability (%)'],
            vertical_spacing=0.1
        )

        sensors = ['temperature', 'pressure', 'radiation', 'flow_rate', 'vibration']
        colors = ['red', 'blue', 'green', 'orange', 'purple']

        for i, (sensor, color) in enumerate(zip(sensors, colors)):
            row = (i // 2) + 1
            col = (i % 2) + 1

            fig.add_trace(
                go.Scatter(
                    x=data.index,
                    y=data[sensor],
                    mode='lines',
                    name=sensor.replace('_', ' ').title(),
                    line=dict(color=color, width=2)
                ),
                row=row, col=col
            )

        # Add leak probability if detector available
        if detector:
            try:
                predictions = detector.predict(data.drop('leak_detected', axis=1, errors='ignore'))
                leak_probs = predictions.get('probabilities', [0] * len(data)) if predictions else [0] * len(data)
                if isinstance(leak_probs, np.ndarray):
                    leak_probs = leak_probs.flatten()

                fig.add_trace(
                    go.Scatter(
                        x=data.index,
                        y=[p * 100 for p in leak_probs],
                        mode='lines',
                        name='Leak Probability',
                        line=dict(color='red', width=3, dash='dash')
                    ),
                    row=3, col=2
                )
            except:
                pass

        fig.update_layout(
            height=800,
            showlegend=True,
            title_text="Sensor Trends and Leak Detection",
            title_x=0.5
        )

        return jsonify(json.loads(fig.to_json()))

    except Exception as e:
        logger.error(f"Error creating sensor trends chart: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/charts/correlation-matrix', methods=['GET'])
def get_correlation_matrix():
    """Get correlation matrix chart"""
    try:
        loader = DataLoader()
        data = loader.generate_sample_data(n_samples=200, leak_probability=0.1)

        # Calculate correlation matrix
        corr_matrix = data.select_dtypes(include=[np.number]).corr()

        # Create heatmap
        fig = go.Figure(data=go.Heatmap(
            z=corr_matrix.values,
            x=corr_matrix.columns,
            y=corr_matrix.columns,
            colorscale='RdBu',
            zmin=-1, zmax=1,
            text=np.round(corr_matrix.values, 2),
            texttemplate='%{text}',
            textfont={"size": 10},
            hoverongaps=False
        ))

        fig.update_layout(
            title="Sensor Correlation Matrix",
            title_x=0.5,
            height=600,
            xaxis=dict(tickangle=-45)
        )

        return jsonify(json.loads(fig.to_json()))

    except Exception as e:
        logger.error(f"Error creating correlation matrix: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/charts/risk-distribution', methods=['GET'])
def get_risk_distribution():
    """Get risk level distribution chart"""
    try:
        loader = DataLoader()
        data = loader.generate_sample_data(n_samples=500, leak_probability=0.1)

        # Categorize risk levels
        risk_levels = []
        for _, row in data.iterrows():
            severity, _ = get_severity_level(row.to_dict())
            risk_levels.append(severity)

        # Count occurrences
        risk_counts = pd.Series(risk_levels).value_counts()

        # Create pie chart
        colors = {'NORMAL': 'green', 'LOW': 'yellow', 'MEDIUM': 'orange', 'HIGH': 'red', 'CRITICAL': 'darkred'}

        fig = go.Figure(data=[go.Pie(
            labels=risk_counts.index,
            values=risk_counts.values,
            marker_colors=[colors.get(level, 'gray') for level in risk_counts.index],
            textinfo='label+percent',
            insidetextorientation='radial'
        )])

        fig.update_layout(
            title="Risk Level Distribution",
            title_x=0.5,
            height=500
        )

        return jsonify(json.loads(fig.to_json()))

    except Exception as e:
        logger.error(f"Error creating risk distribution chart: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/charts/leak-prediction', methods=['GET'])
def get_leak_prediction_chart():
    """Get leak prediction over time chart"""
    try:
        loader = DataLoader()
        data = loader.generate_sample_data(n_samples=100, leak_probability=0.1)

        if detector:
            predictions = detector.predict(data.drop('leak_detected', axis=1, errors='ignore'))
            actual_leaks = data['leak_detected'].values

            fig = make_subplots(rows=2, cols=1,
                              subplot_titles=['Leak Probability Over Time', 'Prediction vs Actual'],
                              vertical_spacing=0.2)

            # Leak probability over time
            leak_probs = predictions.get('probabilities', [0] * len(data)) if predictions else [0] * len(data)
            if isinstance(leak_probs, np.ndarray):
                leak_probs = leak_probs.flatten()

            fig.add_trace(
                go.Scatter(
                    x=data.index,
                    y=[p * 100 for p in leak_probs],
                    mode='lines',
                    name='Leak Probability (%)',
                    line=dict(color='red', width=2)
                ),
                row=1, col=1
            )

            # Prediction vs Actual
            predicted_leaks = predictions.get('predictions', [0] * len(data)) if predictions else [0] * len(data)

            fig.add_trace(
                go.Scatter(
                    x=data.index,
                    y=actual_leaks,
                    mode='lines',
                    name='Actual Leaks',
                    line=dict(color='blue', width=2)
                ),
                row=2, col=1
            )

            fig.add_trace(
                go.Scatter(
                    x=data.index,
                    y=predicted_leaks,
                    mode='lines',
                    name='Predicted Leaks',
                    line=dict(color='orange', width=2, dash='dash')
                ),
                row=2, col=1
            )

            fig.update_layout(
                height=700,
                title_text="Leak Detection Analysis",
                title_x=0.5,
                showlegend=True
            )

            return jsonify(json.loads(fig.to_json()))
        else:
            return jsonify({'error': 'Model not loaded'}), 500

    except Exception as e:
        logger.error(f"Error creating leak prediction chart: {str(e)}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    initialize_detector()
    app.run(
        host=FLASK_CONFIG['host'],
        port=FLASK_CONFIG['port'],
        debug=FLASK_CONFIG['debug']
    )

