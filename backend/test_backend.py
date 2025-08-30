import requests
import json

# Test clause
test_clause = """For a period of two (2) years following the termination of employment, the Employee shall not, directly or indirectly, engage in any business that competes with the Company within a 50-mile radius of any Company location where the Employee performed services."""

# Backend API endpoint
url = "http://localhost:8000/analyze"

# Request payload
payload = {"clause": test_clause}

# Make the request
print("Sending request to backend...")
try:
    response = requests.post(url, json=payload)
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        print("Success! Response:")
        print(json.dumps(response.json(), indent=2))
    else:
        print(f"Error: {response.text}")
        
except Exception as e:
    print(f"Exception occurred: {e}")