"""
Debug Flask Routes Registration
Shows all routes Flask actually has registered
"""
import sys
import requests
from pathlib import Path

# Add project to path
sys.path.insert(0, str(Path.cwd()))

try:
    from app import app
    
    print("\n" + "="*90)
    print("FLASK ROUTES REGISTERED IN app.py")
    print("="*90 + "\n")
    
    # Get all routes from Flask's url_map
    routes = []
    for rule in app.url_map.iter_rules():
        if rule.endpoint != 'static':
            methods = ','.join([m for m in rule.methods if m not in ['HEAD', 'OPTIONS']])
            routes.append({
                'rule': str(rule.rule),
                'endpoint': rule.endpoint,
                'methods': methods
            })
    
    # Sort by rule
    routes.sort(key=lambda x: x['rule'])
    
    # Print formatted table
    print(f"{'Rule':<40} {'Endpoint':<30} {'Methods':<15}")
    print("-" * 90)
    
    for route in routes:
        print(f"{route['rule']:<40} {route['endpoint']:<30} {route['methods']:<15}")
    
    print("\n" + "="*90)
    print(f"Total routes registered: {len(routes)}")
    print("="*90 + "\n")

except Exception as e:
    print(f"\nERROR: {str(e)}\n")
    import traceback
    traceback.print_exc()
