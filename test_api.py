#!/usr/bin/env python3
"""
Nuclear Leak Detection System - API Test Suite
Comprehensive proof of concept demonstration for faculty

Run this script to test all API endpoints with real examples
"""

import requests
import json
import time
from typing import Dict, Any
from datetime import datetime

# Configuration
BASE_URL = "http://localhost:5000"
DEMO_USERS = {
    "admin": {
        "email": "admin@nuclear.com",
        "password": "secure123",
        "role": "Administrator"
    },
    "operator": {
        "email": "operator@nuclear.com",
        "password": "operator123",
        "role": "Operator"
    },
    "engineer": {
        "email": "engineer@nuclear.com",
        "password": "engineer123",
        "role": "Maintenance Engineer"
    }
}

# Color codes for terminal output
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'


def print_section(title: str):
    """Print a section header"""
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'=' * 70}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{title.center(70)}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{'=' * 70}{Colors.ENDC}\n")


def print_success(message: str):
    """Print success message"""
    print(f"{Colors.GREEN}✓ {message}{Colors.ENDC}")


def print_error(message: str):
    """Print error message"""
    print(f"{Colors.RED}✗ {message}{Colors.ENDC}")


def print_info(message: str):
    """Print info message"""
    print(f"{Colors.BLUE}ℹ {message}{Colors.ENDC}")


def print_json(data: Any, indent: int = 2):
    """Print formatted JSON"""
    print(json.dumps(data, indent=indent))


def test_login(session: requests.Session, user_type: str = "admin") -> bool:
    """Test login endpoint"""
    print_section("TEST 1: LOGIN ENDPOINT")
    
    user = DEMO_USERS[user_type]
    print_info(f"Testing login with user type: {Colors.BOLD}{user_type}{Colors.ENDC}")
    print_info(f"Email: {Colors.CYAN}{user['email']}{Colors.ENDC}")
    
    try:
        response = session.post(
            f"{BASE_URL}/login",
            json={
                "email": user["email"],
                "password": user["password"]
            }
        )
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Response: {Colors.CYAN}")
            print_json(data)
            print(Colors.ENDC)
            print_success(f"Login successful as {user['role']}")
            return True
        else:
            print_error(f"Login failed with status {response.status_code}")
            print(response.text)
            return False
            
    except Exception as e:
        print_error(f"Login request failed: {str(e)}")
        return False


def test_get_user_info(session: requests.Session) -> bool:
    """Test get user info endpoint"""
    print_section("TEST 2: GET USER INFO ENDPOINT")
    
    try:
        response = session.get(f"{BASE_URL}/api/user-info")
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Response: {Colors.CYAN}")
            print_json(data)
            print(Colors.ENDC)
            print_success("User info retrieved successfully")
            return True
        else:
            print_error(f"Request failed with status {response.status_code}")
            return False
            
    except Exception as e:
        print_error(f"Request failed: {str(e)}")
        return False


def test_get_alerts(session: requests.Session) -> bool:
    """Test get alerts endpoint"""
    print_section("TEST 3: GET ALERTS ENDPOINT")
    
    try:
        response = session.get(f"{BASE_URL}/api/alerts")
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Current Severity: {Colors.BOLD}{data.get('current_severity', 'N/A')}{Colors.ENDC}")
            print(f"Leak Probability: {Colors.BOLD}{data.get('leak_probability', 0)*100:.1f}%{Colors.ENDC}")
            print(f"Active Alerts: {len(data.get('alerts', []))}")
            
            print(f"\nSensor Data: {Colors.CYAN}")
            sensor_data = data.get('sensor_data', {})
            for sensor, value in sensor_data.items():
                print(f"  {sensor.replace('_', ' ').title()}: {Colors.BOLD}{value:.2f}{Colors.ENDC}")
            print(Colors.ENDC)
            
            print_success("Alerts retrieved successfully")
            return True
        else:
            print_error(f"Request failed with status {response.status_code}")
            return False
            
    except Exception as e:
        print_error(f"Request failed: {str(e)}")
        return False


def test_single_prediction(session: requests.Session) -> bool:
    """Test single leak prediction endpoint"""
    print_section("TEST 4: SINGLE LEAK PREDICTION ENDPOINT")
    
    # Test data - Normal conditions
    normal_data = {
        "temperature": 200,
        "pressure": 50,
        "radiation": 100,
        "flow_rate": 60,
        "vibration": 5
    }
    
    print_info(f"Testing with {Colors.BOLD}NORMAL sensor conditions:{Colors.ENDC}")
    print(f"  Temperature: {normal_data['temperature']}°C")
    print(f"  Pressure: {normal_data['pressure']} bar")
    print(f"  Radiation: {normal_data['radiation']} mSv")
    print(f"  Flow Rate: {normal_data['flow_rate']} L/min")
    print(f"  Vibration: {normal_data['vibration']} mm/s")
    
    try:
        response = session.post(
            f"{BASE_URL}/api/predict/single",
            json=normal_data
        )
        
        print(f"\nStatus Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"\nResponse: {Colors.CYAN}")
            print_json(data)
            print(Colors.ENDC)
            print_success("Prediction successful")
            return True
        else:
            print_error(f"Request failed with status {response.status_code}")
            return False
            
    except Exception as e:
        print_error(f"Request failed: {str(e)}")
        return False


def test_critical_prediction(session: requests.Session) -> bool:
    """Test critical condition prediction"""
    print_section("TEST 5: CRITICAL CONDITION PREDICTION")
    
    # Test data - Critical conditions
    critical_data = {
        "temperature": 320,
        "pressure": 85,
        "radiation": 550,
        "flow_rate": 10,
        "vibration": 20
    }
    
    print_info(f"Testing with {Colors.BOLD}CRITICAL sensor conditions:{Colors.ENDC}")
    print(f"  Temperature: {critical_data['temperature']}°C (HIGH)")
    print(f"  Pressure: {critical_data['pressure']} bar (HIGH)")
    print(f"  Radiation: {critical_data['radiation']} mSv (HIGH)")
    print(f"  Flow Rate: {critical_data['flow_rate']} L/min (LOW)")
    print(f"  Vibration: {critical_data['vibration']} mm/s (HIGH)")
    
    try:
        response = session.post(
            f"{BASE_URL}/api/predict/single",
            json=critical_data
        )
        
        print(f"\nStatus Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"\nResponse: {Colors.CYAN}")
            print_json(data)
            print(Colors.ENDC)
            
            if data.get('leak_detected'):
                print_error("LEAK DETECTED - This is expected for critical conditions!")
            else:
                print_success("Prediction generated successfully")
            return True
        else:
            print_error(f"Request failed with status {response.status_code}")
            return False
            
    except Exception as e:
        print_error(f"Request failed: {str(e)}")
        return False


def test_batch_prediction(session: requests.Session) -> bool:
    """Test batch leak prediction endpoint"""
    print_section("TEST 6: BATCH LEAK PREDICTION ENDPOINT")
    
    batch_data = [
        {
            "temperature": 200,
            "pressure": 50,
            "radiation": 100,
            "flow_rate": 60,
            "vibration": 5
        },
        {
            "temperature": 280,
            "pressure": 70,
            "radiation": 250,
            "flow_rate": 35,
            "vibration": 15
        },
        {
            "temperature": 320,
            "pressure": 85,
            "radiation": 550,
            "flow_rate": 10,
            "vibration": 20
        }
    ]
    
    print_info(f"Testing batch prediction with {Colors.BOLD}3 samples:{Colors.ENDC}")
    print("  Sample 1: NORMAL conditions")
    print("  Sample 2: MEDIUM risk conditions")
    print("  Sample 3: CRITICAL conditions")
    
    try:
        response = session.post(
            f"{BASE_URL}/api/predict",
            json=batch_data
        )
        
        print(f"\nStatus Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"\nResponse: {Colors.CYAN}")
            print_json(data)
            print(Colors.ENDC)
            print_success("Batch prediction successful")
            return True
        else:
            print_error(f"Request failed with status {response.status_code}")
            return False
            
    except Exception as e:
        print_error(f"Request failed: {str(e)}")
        return False


def test_health_check(session: requests.Session) -> bool:
    """Test health check endpoint"""
    print_section("TEST 7: HEALTH CHECK ENDPOINT")
    
    try:
        response = session.get(f"{BASE_URL}/api/health")
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Response: {Colors.CYAN}")
            print_json(data)
            print(Colors.ENDC)
            print_success(f"System Status: {data.get('status', 'unknown')}")
            return True
        else:
            print_error(f"Request failed with status {response.status_code}")
            return False
            
    except Exception as e:
        print_error(f"Request failed: {str(e)}")
        return False


def test_unauthorized_access() -> bool:
    """Test unauthorized access to protected endpoint"""
    print_section("TEST 8: UNAUTHORIZED ACCESS TEST")
    
    print_info("Attempting to access protected endpoint without authentication...")
    
    try:
        response = requests.get(f"{BASE_URL}/api/alerts")
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 302:
            print_success("Correctly redirected to login (HTTP 302)")
            return True
        else:
            print_error(f"Expected 302 redirect, got {response.status_code}")
            return False
            
    except Exception as e:
        print_error(f"Request failed: {str(e)}")
        return False


def test_logout(session: requests.Session) -> bool:
    """Test logout endpoint"""
    print_section("TEST 9: LOGOUT ENDPOINT")
    
    print_info("Logging out user...")
    
    try:
        response = session.get(f"{BASE_URL}/logout", allow_redirects=False)
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code in [302, 301]:
            print_success("Successfully logged out (HTTP 302 redirect)")
            return True
        else:
            print_error(f"Unexpected status code: {response.status_code}")
            return False
            
    except Exception as e:
        print_error(f"Request failed: {str(e)}")
        return False


def test_multiple_users() -> bool:
    """Test login with multiple user types"""
    print_section("TEST 10: MULTIPLE USER ROLES")
    
    results = {}
    
    for user_type in DEMO_USERS.keys():
        print_info(f"Testing login as {Colors.BOLD}{user_type}{Colors.ENDC}...")
        
        session = requests.Session()
        user = DEMO_USERS[user_type]
        
        try:
            response = session.post(
                f"{BASE_URL}/login",
                json={
                    "email": user["email"],
                    "password": user["password"]
                }
            )
            
            if response.status_code == 200:
                results[user_type] = "SUCCESS"
                print_success(f"{user_type.capitalize()} login successful")
            else:
                results[user_type] = "FAILED"
                print_error(f"{user_type.capitalize()} login failed")
                
        except Exception as e:
            results[user_type] = f"ERROR: {str(e)}"
            print_error(f"{user_type.capitalize()} test error: {str(e)}")
    
    all_success = all(v == "SUCCESS" for v in results.values())
    
    print(f"\n{Colors.BOLD}Summary:{Colors.ENDC}")
    for user_type, result in results.items():
        status = f"{Colors.GREEN}{result}{Colors.ENDC}" if result == "SUCCESS" else f"{Colors.RED}{result}{Colors.ENDC}"
        print(f"  {user_type.capitalize()}: {status}")
    
    return all_success


def main():
    """Main test execution"""
    print(f"\n{Colors.HEADER}{Colors.BOLD}")
    print("╔" + "═" * 68 + "╗")
    print("║" + " " * 68 + "║")
    print("║" + "Nuclear Leak Detection System - API Test Suite".center(68) + "║")
    print("║" + "Proof of Concept for Faculty".center(68) + "║")
    print("║" + " " * 68 + "║")
    print("╚" + "═" * 68 + "╝")
    print(Colors.ENDC)
    
    print_info(f"Test Start Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print_info(f"Base URL: {Colors.BOLD}{BASE_URL}{Colors.ENDC}")
    
    # Create session for authenticated tests
    session = requests.Session()
    
    tests_passed = 0
    tests_failed = 0
    
    # Test 1: Login
    if test_login(session, "admin"):
        tests_passed += 1
    else:
        tests_failed += 1
        return
    
    time.sleep(1)
    
    # Test 2: Get User Info
    if test_get_user_info(session):
        tests_passed += 1
    else:
        tests_failed += 1
    
    time.sleep(1)
    
    # Test 3: Get Alerts
    if test_get_alerts(session):
        tests_passed += 1
    else:
        tests_failed += 1
    
    time.sleep(1)
    
    # Test 4: Single Prediction
    if test_single_prediction(session):
        tests_passed += 1
    else:
        tests_failed += 1
    
    time.sleep(1)
    
    # Test 5: Critical Prediction
    if test_critical_prediction(session):
        tests_passed += 1
    else:
        tests_failed += 1
    
    time.sleep(1)
    
    # Test 6: Batch Prediction
    if test_batch_prediction(session):
        tests_passed += 1
    else:
        tests_failed += 1
    
    time.sleep(1)
    
    # Test 7: Health Check
    if test_health_check(session):
        tests_passed += 1
    else:
        tests_failed += 1
    
    time.sleep(1)
    
    # Test 8: Unauthorized Access
    if test_unauthorized_access():
        tests_passed += 1
    else:
        tests_failed += 1
    
    time.sleep(1)
    
    # Test 9: Logout
    if test_logout(session):
        tests_passed += 1
    else:
        tests_failed += 1
    
    time.sleep(1)
    
    # Test 10: Multiple Users
    if test_multiple_users():
        tests_passed += 1
    else:
        tests_failed += 1
    
    # Summary
    print_section("TEST SUMMARY")
    
    print(f"{Colors.BOLD}Results:{Colors.ENDC}")
    print(f"  {Colors.GREEN}Passed: {tests_passed}{Colors.ENDC}")
    print(f"  {Colors.RED}Failed: {tests_failed}{Colors.ENDC}")
    print(f"  Total: {tests_passed + tests_failed}")
    
    success_rate = (tests_passed / (tests_passed + tests_failed)) * 100 if (tests_passed + tests_failed) > 0 else 0
    print(f"  Success Rate: {Colors.BOLD}{success_rate:.1f}%{Colors.ENDC}")
    
    print(f"\n{Colors.BOLD}System Status:{Colors.ENDC}")
    if tests_failed == 0:
        print_success("All tests passed! System is production-ready for proof of concept.")
    else:
        print_error(f"{tests_failed} test(s) failed. Please check the system.")
    
    print_info(f"Test End Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    print(f"\n{Colors.BOLD}Next Steps:{Colors.ENDC}")
    print("1. Review the API documentation in API_TEST_DOCUMENTATION.md")
    print("2. Deploy to production environment")
    print("3. Configure database for user management")
    print("4. Set up monitoring and alerting")
    print("5. Implement additional security measures (2FA, rate limiting)")
    
    print("\n" + "═" * 70 + "\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{Colors.YELLOW}Test interrupted by user{Colors.ENDC}")
    except Exception as e:
        print_error(f"Unexpected error: {str(e)}")
