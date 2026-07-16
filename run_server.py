"""
Minimal Nuclear Leak Detector Web Server
Serves visualizations without heavy ML dependencies
"""
from flask import Flask, render_template
from pathlib import Path
import os

app = Flask(__name__)

# Get the results directory
RESULTS_DIR = Path(__file__).parent / "results" / "mining_results"

# Ensure results directory exists
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

@app.route('/')
def index():
    print(f"[DEBUG] Serving index page")
    return render_template('visualizations.html')

@app.route('/visualizations')
def visualizations():
    print(f"[DEBUG] Serving visualizations page")
    return render_template('visualizations.html')

@app.route('/results/mining_results/<filename>')
def serve_results_mining(filename):
    """Serve generated visualization files from mining_results directory"""
    file_path = RESULTS_DIR / filename
    
    print(f"[DEBUG] Requested file: {filename}")
    print(f"[DEBUG] Full path: {file_path}")
    print(f"[DEBUG] File exists: {file_path.exists()}")
    
    if file_path.exists() and file_path.is_file():
        print(f"[DEBUG] Serving: {filename}")
        with open(file_path, 'rb') as f:
            file_data = f.read()
        return file_data, 200, {
            'Content-Type': 'image/png',
            'Content-Disposition': f'inline; filename="{filename}"'
        }
    
    print(f"[DEBUG] File not found: {file_path}")
    return f"File not found: {filename}", 404

@app.route('/results/<path:filepath>')
def serve_results_generic(filepath):
    """Generic route to serve files from results directory"""
    file_path = RESULTS_DIR / filepath
    
    print(f"[DEBUG] Generic route requested: {filepath}")
    print(f"[DEBUG] Full path: {file_path}")
    
    if file_path.exists() and file_path.is_file():
        print(f"[DEBUG] Serving (generic): {filepath}")
        with open(file_path, 'rb') as f:
            file_data = f.read()
        return file_data, 200, {
            'Content-Type': 'image/png',
            'Content-Disposition': f'inline; filename="{filepath}"'
        }
    
    print(f"[DEBUG] File not found (generic): {file_path}")
    return f"File not found: {filepath}", 404

if __name__ == '__main__':
    print("\n" + "="*60)
    print("NUCLEAR LEAK DETECTION - WEB SERVER")
    print("="*60)
    print("\nServer starting on: http://localhost:5000")
    print("Visualizations page: http://localhost:5000/visualizations")
    print("\nPress CTRL+C to stop the server\n")
    
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=False,
        use_reloader=False,
        threaded=False
    )
