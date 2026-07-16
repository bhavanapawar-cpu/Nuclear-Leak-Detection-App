"""
Flask Route Verification Script
Tests all routes to verify they're accessible
"""
import requests
import json
from time import sleep

BASE_URL = "http://127.0.0.1:5000"

def test_route(method, endpoint, name, expected_status=None):
    """Test a single route"""
    try:
        url = f"{BASE_URL}{endpoint}"
        if method == "POST":
            response = requests.post(url, json={}, timeout=5)
        else:
            response = requests.get(url, timeout=5)
        
        status = "✓" if (expected_status is None or response.status_code == expected_status) else "✗"
        print(f"{status} {method:6} {endpoint:40} [{response.status_code}] {name}")
        return True
    except requests.exceptions.ConnectionError:
        print(f"✗ {method:6} {endpoint:40} [OFFLINE] {name} - Server not responding")
        return False
    except Exception as e:
        print(f"✗ {method:6} {endpoint:40} [ERROR] {name} - {str(e)}")
        return False

def main():
    print("\n" + "="*90)
    print("FLASK ROUTE VERIFICATION")
    print("="*90 + "\n")
    
    # Wait for server to start
    print("Waiting for server to start...", end="")
    for i in range(15):
        try:
            requests.get(f"{BASE_URL}/login", timeout=1)
            print(" ✓ ONLINE\n")
            break
        except:
            print(".", end="", flush=True)
            sleep(1)
    else:
        print(" TIMEOUT - Server not responding!\n")
        return
    
    routes = [
        ("GET",  "/",                              "Home (redirects to /dashboard)"),
        ("GET",  "/login",                         "Login page"),
        ("POST", "/login",                         "Login POST"),
        ("GET",  "/logout",                        "Logout"),
        ("GET",  "/dashboard",                     "📊 MAIN DASHBOARD (RENDERS index.html)"),
        ("GET",  "/visualizations",                "Visualizations page"),
        ("GET",  "/api/user-info",                 "Get user info"),
        ("POST", "/api/predict",                   "Leak prediction"),
        ("POST", "/api/predict/single",            "Single sample prediction"),
        ("GET",  "/api/health",                    "Health check (requires auth)"),
        ("GET",  "/api/alerts",                    "Get current alerts"),
        ("GET",  "/api/charts/sensor-trends",      "Sensor trends chart (requires auth)"),
        ("GET",  "/api/charts/correlation-matrix", "Correlation matrix"),
        ("GET",  "/api/charts/risk-distribution",  "Risk distribution chart"),
        ("GET",  "/api/charts/leak-prediction",    "Leak prediction chart"),
    ]
    
    print(f"{'Method':<8} {'Endpoint':<40} {'Name':<40}")
    print("-" * 90)
    
    for method, endpoint, name in routes:
        test_route(method, endpoint, name)
    
    print("\n" + "="*90)
    print("ROUTE VERIFICATION COMPLETE")
    print("="*90)
    print("\n✓ If /dashboard shows [200], access it at: http://127.0.0.1:5000/dashboard\n")

if __name__ == "__main__":
    main()
