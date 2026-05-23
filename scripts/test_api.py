"""
OpenWeatherMap API Diagnostic Script
Run: python scripts/test_api.py
"""

import os
import sys
import requests
from dotenv import load_dotenv

# Load .env file
load_dotenv()

print("=" * 60)
print("OpenWeatherMap API Diagnostic")
print("=" * 60)

# Step 1: Check if key exists in .env
api_key = os.getenv("OPENWEATHER_API_KEY")

if not api_key:
    print("❌ FAIL: OPENWEATHER_API_KEY not found in .env file")
    print("   Fix: Open .env and add: OPENWEATHER_API_KEY=your_key_here")
    sys.exit(1)
else:
    print(f"✅ Key found: {api_key[:6]}...{api_key[-4:]}")

print()

# Step 2: Test basic API call
print("Testing API call for Lahore...")
try:
    url = f"https://api.openweathermap.org/data/2.5/weather"
    params = {
        "q": "Lahore,PK",
        "appid": api_key,
        "units": "metric"
    }
    response = requests.get(url, params=params, timeout=10)
    
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ SUCCESS! Weather for Lahore:")
        print(f"   Temperature : {data['main']['temp']}°C")
        print(f"   Humidity    : {data['main']['humidity']}%")
        print(f"   Condition   : {data['weather'][0]['description']}")
        print(f"   Wind Speed  : {data['wind']['speed']} m/s")
        
    elif response.status_code == 401:
        print("❌ FAIL: Invalid API key (401 Unauthorized)")
        print("   Fix: Go to openweathermap.org → API Keys tab → copy key again")
        print(f"   Response: {response.json()}")
        
    elif response.status_code == 429:
        print("❌ FAIL: Too many requests (429 Rate Limited)")
        print("   Fix: Wait 1 hour — free tier allows 60 calls/minute")
        print(f"   Response: {response.json()}")
        
    elif response.status_code == 404:
        print("❌ FAIL: City not found (404)")
        print(f"   Response: {response.json()}")
        
    else:
        print(f"❌ FAIL: Unexpected status {response.status_code}")
        print(f"   Response: {response.json()}")

except requests.exceptions.ConnectionError:
    print("❌ FAIL: No internet connection")
    print("   Fix: Check your internet and try again")
    
except requests.exceptions.Timeout:
    print("❌ FAIL: Request timed out")
    print("   Fix: Check your internet connection")
    
except Exception as e:
    print(f"❌ FAIL: Unexpected error: {e}")

print()

# Step 3: Test all 5 Punjab districts
print("=" * 60)
print("Testing all 5 Punjab districts...")
print("=" * 60)

districts = [
    ("Lahore", 31.5204, 74.3587),
    ("Faisalabad", 31.4154, 72.9994),
    ("Multan", 30.1575, 71.5249),
    ("Rawalpindi", 33.5651, 73.0169),
    ("Gujranwala", 32.1877, 74.1945),
]

success_count = 0
for name, lat, lon in districts:
    try:
        url = "https://api.openweathermap.org/data/2.5/weather"
        params = {"lat": lat, "lon": lon, "appid": api_key, "units": "metric"}
        r = requests.get(url, params=params, timeout=10)
        if r.status_code == 200:
            d = r.json()
            print(f"✅ {name}: {d['main']['temp']}°C, {d['weather'][0]['description']}")
            success_count += 1
        else:
            print(f"❌ {name}: Failed ({r.status_code})")
    except Exception as e:
        print(f"❌ {name}: Error — {e}")

print()
print(f"Result: {success_count}/5 districts working")

# Step 4: Check climate_client.py is loading key correctly
print()
print("=" * 60)
print("Checking climate_client.py...")
print("=" * 60)

try:
    sys.path.insert(0, os.path.abspath("."))
    from src.data_pipeline.climate_client import ClimateClient
    client = ClimateClient()
    
    if hasattr(client, 'api_key') and client.api_key:
        print(f"✅ ClimateClient loaded key: {client.api_key[:6]}...{client.api_key[-4:]}")
    elif hasattr(client, 'api_key') and not client.api_key:
        print("❌ ClimateClient has api_key attribute but it is EMPTY")
        print("   Fix: Check climate_client.py is calling load_dotenv() at the top")
    else:
        print("⚠️  ClimateClient has no api_key attribute — checking differently")
    
    # Try calling fetch_current_weather (ClimateClient method)
    print("Calling fetch_current_weather('Lahore')...")
    result = client.fetch_current_weather("Lahore")
    if result and result.get("temperature") is not None:
        print(f"✅ fetch_current_weather works: temp={result['temperature']}°C source={result.get('source')}")
    else:
        print(f"❌ fetch_current_weather returned empty or None: {result}")

    from src.data_pipeline.climate_client import get_current_weather as module_weather
    print("Calling module get_current_weather('Lahore')...")
    wrapped = module_weather("Lahore")
    print(f"✅ module get_current_weather: {wrapped}")
        
except ImportError as e:
    print(f"❌ Cannot import ClimateClient: {e}")
except Exception as e:
    print(f"❌ ClimateClient error: {e}")

print()
print("=" * 60)
print("Diagnostic complete. Share the output above to get your fix.")
print("=" * 60)
