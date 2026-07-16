"""Minimal Flask app for testing"""
from flask import Flask

app = Flask(__name__)

@app.route('/')
def index():
    return "OK"

@app.route('/visualizations')
def visualizations():
    with open('templates/visualizations.html', 'r') as f:
        return f.read()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False, threaded=False)
