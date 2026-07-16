"""Test Flask app with debug output"""
import sys
import traceback
import os

sys.path.insert(0, 'c:\\Users\\BHAVANA PAWAR\\OneDrive\\Documents\\NUCLEAR LEAK  DETECTOR')
os.chdir('c:\\Users\\BHAVANA PAWAR\\OneDrive\\Documents\\NUCLEAR LEAK  DETECTOR')

try:
    print("[1] Importing Flask app...")
    from app import app
    print("[2] Starting Flask server...")
    
    # Add before_request hook to catch errors
    @app.before_request
    def before_request():
        print(f"[REQUEST] {__import__('flask').request.method} {__import__('flask').request.path}")
    
    print("[3] Running app...")
    app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False, threaded=False, processes=1)
    
except SystemExit:
    print("[EXIT] System exit called")
except Exception as e:
    print(f"[ERROR] {type(e).__name__}: {str(e)}")
    traceback.print_exc()
    import sys
    sys.exit(1)
