"""
Minimal Flask app for Nuclear Power Plant Leak Detection System
Provides homepage, login/logout, dashboard and a `/predict` endpoint.
Session-based authentication with password hashing.

To run locally:
    python website/app.py

"""
from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import random, datetime

app = Flask(__name__, static_folder='static', template_folder='templates')
app.secret_key = 'replace-with-a-secure-random-secret'  # change for production


# Simple in-memory user store (for demo). In production use a DB.
USERS = {
    'admin@nuclear.com': {
        'password_hash': generate_password_hash('secure123'),
        'full_name': 'Admin User'
    }
}


def login_required(f):
    @wraps(f)
    def wrapped(*args, **kwargs):
        if 'user_email' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return wrapped


def compute_leak_probability(sensor):
    """Simple rule-based leak probability estimator.

    This is a stand-in for a trained ML model. Combines normalized
    contributions from temperature, pressure and radiation.
    """
    temp = sensor.get('temperature', 0)
    pres = sensor.get('pressure', 0)
    rad = sensor.get('radiation', 0)

    score = 0.0
    # Temperature contribution
    if temp > 300:
        score += 0.5
    elif temp > 250:
        score += 0.3
    elif temp > 200:
        score += 0.1

    # Pressure contribution
    if pres > 80:
        score += 0.3
    elif pres > 60:
        score += 0.15

    # Radiation contribution
    if rad > 500:
        score += 0.3
    elif rad > 200:
        score += 0.12

    # Bound between 0 and 1
    return min(max(score, 0.0), 1.0)


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        return render_template('login.html')

    # POST
    email = request.form.get('email', '').strip().lower()
    password = request.form.get('password', '')
    if not email or not password:
        return render_template('login.html', error='Email and password are required')

    user = USERS.get(email)
    if user and check_password_hash(user['password_hash'], password):
        session['user_email'] = email
        session['user_name'] = user.get('full_name', email)
        return redirect(url_for('dashboard'))

    # For demo: allow any email/password if not in USERS (optional)
    # Comment out following block to enforce only registered users
    session['user_email'] = email
    session['user_name'] = email.split('@')[0].title()
    return redirect(url_for('dashboard'))


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))


@app.route('/dashboard')
@login_required
def dashboard():
    user_email = session.get('user_email')
    return render_template('dashboard.html', user_email=user_email)


@app.route('/predict', methods=['POST'])
@login_required
def predict():
    """Accepts JSON payload with sensor values and returns prediction results.

    Returns sample time-series for plotting and leak_probability.
    """
    data = request.get_json() or {}
    sensor = {
        'temperature': float(data.get('temperature', 0)),
        'pressure': float(data.get('pressure', 0)),
        'radiation': float(data.get('radiation', 0))
    }

    leak_prob = compute_leak_probability(sensor)

    # Create a small timeseries for the prediction graph (demo)
    now = datetime.datetime.utcnow()
    times = [(now - datetime.timedelta(minutes=5*i)).isoformat() for i in range(12)][::-1]
    predictions = [round(max(0.0, min(1.0, leak_prob + random.uniform(-0.15, 0.15))), 3) for _ in times]

    return jsonify({
        'success': True,
        'sensor': sensor,
        'leak_probability': leak_prob,
        'times': times,
        'predictions': predictions
    })


if __name__ == '__main__':
    # For production (Render): debug=False, listen on 0.0.0.0
    app.run(debug=False, host='0.0.0.0', port=5000)
