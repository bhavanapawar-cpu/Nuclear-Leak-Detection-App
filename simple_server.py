"""Simple Flask server for testing"""
from flask import Flask

app = Flask(__name__)

@app.route('/')
def index():
    return "OK - Server is running!"

@app.route('/visualizations')
def visualizations():
    return """
    <!DOCTYPE html>
    <html>
    <head><title>Visualizations</title></head>
    <body>
        <h1>Analysis Visualizations</h1>
        <p>Server is running correctly!</p>
    </body>
    </html>
    """

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False)
