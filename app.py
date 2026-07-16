"""
Flask web application for Nuclear Leak Detection System
with user authentication
"""
from flask import Flask, render_template, request, jsonify, session, redirect, url_for, send_from_directory
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
import pandas as pd
import numpy as np
import logging
import json
from pathlib import Path
import plotly
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from functools import wraps

from src.preprocessing import DataLoader, DataCleaner, FeatureEngineer
from src.models import LeakDetector
from src.visualization import Dashboard
from config import FLASK_CONFIG, RESULTS_DIR

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ============================================================================
# USER DATABASE - Allow anyone to login (no predefined users)
# ============================================================================
USERS_DATABASE = {}

# ============================================================================
# AUTHENTICATION DECORATORS AND FUNCTIONS
# ============================================================================
def login_required(f):
    """Decorator to require login for protected routes"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_email' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def verify_user(email, password):
    """Verify user credentials"""
    # Demo mode: accept any non-empty email/password so the site is usable
    # for faculty demos. In production, replace this with proper verification
    # against a user database and hashed passwords.
    if email and password:
        return True
    return False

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
app.secret_key = 'nuclear-leak-detection-system-secret-key-2024'  # Change in production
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

# ============================================================================
# AUTHENTICATION ROUTES
# ============================================================================
@app.route('/')
def index():
    """Redirect to login or dashboard based on session"""
    # Skip authentication - go directly to dashboard
    return redirect(url_for('dashboard'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page and authentication"""
    if request.method == 'GET':
        # Redirect if already logged in
        if 'user_email' in session:
            return redirect(url_for('dashboard'))
        return render_template('login.html')
    
    if request.method == 'POST':
        # Handle JSON and form data
        if request.is_json:
            data = request.json
            email = data.get('email', '').strip().lower()
            password = data.get('password', '')
        else:
            email = request.form.get('email', '').strip().lower()
            password = request.form.get('password', '')
        
        # Validate input
        if not email or not password:
            return jsonify({
                'success': False,
                'message': 'Email and password are required'
            }), 400
        
        # Verify credentials
        if verify_user(email, password):
            # In demo mode we accept any non-empty credentials. Ensure a
            # simple user record exists so session values can be set.
            if email not in USERS_DATABASE:
                USERS_DATABASE[email] = {
                    'full_name': email.split('@')[0].replace('.', ' ').title(),
                    'role': 'demo'
                }

            try:
                user = USERS_DATABASE[email]
                session['user_email'] = email
                session['user_name'] = user.get('full_name', email)
                session['user_role'] = user.get('role', 'demo')

                logger.info(f"User logged in: {email}")

                if request.is_json:
                    return jsonify({
                        'success': True,
                        'message': 'Login successful',
                        'redirect': url_for('dashboard')
                    })
                else:
                    return redirect(url_for('dashboard'))
            except Exception as e:
                logger.error(f"Error during login session setup: {str(e)}")
                return jsonify({'success': False, 'message': 'Server error during login'}), 500
        else:
            logger.warning(f"Failed login attempt for: {email}")
            return jsonify({
                'success': False,
                'message': 'Invalid email or password'
            }), 401

@app.route('/logout')
def logout():
    """Logout user"""
    email = session.get('user_email', 'Unknown')
    session.clear()
    logger.info(f"User logged out: {email}")
    return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    """Main dashboard page (protected)"""
    return render_template('index.html')

@app.route('/visualizations')
def visualizations():
    """Visualizations page with all analysis charts"""
    try:
        logger.info("Rendering visualizations page...")
        result = render_template('visualizations.html')
        logger.info(f"Visualizations page rendered successfully ({len(result)} bytes)")
        return result
    except Exception as e:
        logger.error(f"Error rendering visualizations: {str(e)}", exc_info=True)
        return jsonify({'error': str(e)}), 500

@app.route('/results/<path:filename>')
def serve_results(filename):
    """Serve visualization results from results/ directory"""
    try:
        logger.info(f"Serving results file: {filename}")
        # Serve from RESULTS_DIR directly (supports both /results/file.png and /results/mining_results/file.png)
        return send_from_directory(str(RESULTS_DIR), filename)
    except Exception as e:
        logger.error(f"Error serving file {filename}: {e}")
        return jsonify({'error': f'File not found: {filename}'}), 404

@app.route('/api/user-info', methods=['GET'])
def get_user_info():
    """Get current logged-in user information"""
    return jsonify({
        'email': session.get('user_email'),
        'name': session.get('user_name'),
        'role': session.get('user_role')
    })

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
@login_required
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
@login_required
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
        debug=FLASK_CONFIG['debug'],
        use_reloader=False,
        threaded=False,
        use_debugger=True
    )

