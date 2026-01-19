"""
Script to check if backend is running and accessible
"""
import requests
import sys

def check_backend():
    """Check if backend is running"""
    base_url = "http://localhost:8000"
    
    print("🔍 Checking backend status...")
    
    # Check health endpoint
    try:
        response = requests.get(f"{base_url}/health", timeout=5)
        if response.status_code == 200:
            print("✅ Backend is running and healthy")
            print(f"   Response: {response.json()}")
        else:
            print(f"⚠️ Backend responded with status {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Backend is not running or not accessible")
        print("   Make sure backend is started with: uvicorn app.main:app --reload --host 0.0.0.0 --port 8000")
        return False
    except requests.exceptions.Timeout:
        print("❌ Backend request timed out")
        return False
    except Exception as e:
        print(f"❌ Error checking backend: {e}")
        return False
    
    # Check root endpoint
    try:
        response = requests.get(f"{base_url}/", timeout=5)
        if response.status_code == 200:
            print("✅ Root endpoint is accessible")
            print(f"   Response: {response.json()}")
        else:
            print(f"⚠️ Root endpoint returned status {response.status_code}")
    except Exception as e:
        print(f"⚠️ Error checking root endpoint: {e}")
    
    # Check CORS headers
    try:
        response = requests.options(
            f"{base_url}/api/v1/tickets/",
            headers={
                "Origin": "http://localhost:5173",
                "Access-Control-Request-Method": "GET",
            },
            timeout=5
        )
        cors_headers = {
            "access-control-allow-origin": response.headers.get("Access-Control-Allow-Origin"),
            "access-control-allow-methods": response.headers.get("Access-Control-Allow-Methods"),
            "access-control-allow-credentials": response.headers.get("Access-Control-Allow-Credentials"),
        }
        print("✅ CORS headers check:")
        for header, value in cors_headers.items():
            print(f"   {header}: {value}")
    except Exception as e:
        print(f"⚠️ Error checking CORS: {e}")
    
    return True

if __name__ == "__main__":
    success = check_backend()
    sys.exit(0 if success else 1)



