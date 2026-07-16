"""Simplest possible Flask app"""
from flask import Flask

app = Flask(__name__)

@app.route('/visualizations')
def visualizations():
    return "HELLO WORLD"

if __name__ == '__main__':
    print("Starting...")
    try:
        app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False, threaded=False)
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
