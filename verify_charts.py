"""
Verify all chart PNG files are accessible via Flask /results/ route
"""
import requests
import urllib.parse
from pathlib import Path

BASE_URL = "http://127.0.0.1:5000"
CHARTS_DIR = Path("results/mining_results")

# Get all PNG files in the directory
png_files = sorted(CHARTS_DIR.glob("*.png"))

print("\n" + "="*80)
print("CHART AVAILABILITY VERIFICATION")
print("="*80 + "\n")

if not png_files:
    print("NO PNG FILES FOUND IN results/mining_results/")
    exit(1)

print("Found {} PNG files\n".format(len(png_files)))
print("{0:<45} {1:<10} {2:<12}".format("File Name", "Status", "Size (KB)"))
print("-" * 80)

success_count = 0
failed_charts = []

for png_file in png_files:
    filename = png_file.name
    file_url = "{}/results/mining_results/{}".format(BASE_URL, filename)
    
    try:
        response = requests.get(file_url, timeout=5)
        size_kb = len(response.content) / 1024
        
        if response.status_code == 200:
            status = "OK [200]"
            success_count += 1
            print("{0:<45} {1:<10} {2:>10.1f} KB".format(filename, status, size_kb))
        else:
            status = "FAIL [{}]".format(response.status_code)
            failed_charts.append((filename, response.status_code))
            print("{0:<45} {1:<10}".format(filename, status))
    except Exception as e:
        status = "ERROR"
        failed_charts.append((filename, str(e)))
        print("{0:<45} {1:<10}".format(filename, status))

print("\n" + "="*80)
print("RESULTS: {}/{} charts accessible".format(success_count, len(png_files)))
print("="*80)

if failed_charts:
    print("\nFailed Charts:")
    for name, error in failed_charts:
        print("  - {}: {}".format(name, error))
else:
    print("\nALL CHARTS SUCCESSFULLY ACCESSIBLE VIA FLASK!")
    print("Visit: http://127.0.0.1:5000/visualizations")

print("\n")
