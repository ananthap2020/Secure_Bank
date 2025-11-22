#!/usr/bin/env python3
"""
Test script for the JSON API login endpoint
"""

import requests
import json

def test_json_login():
    """Test the JSON API login endpoint"""
    
    # API endpoint
    url = "http://127.0.0.1:8001/login/"
    
    # Test data
    credentials = {
        "username": "admin",
        "password": "admin123"
    }
    
    # Headers for JSON request
    headers = {
        "Content-Type": "application/json"
    }
    
    print("Testing JSON API Login...")
    print(f"URL: {url}")
    print(f"Credentials: {json.dumps(credentials, indent=2)}")
    
    try:
        # Make the POST request
        response = requests.post(url, json=credentials, headers=headers)
        
        print(f"\nResponse Status: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        # Parse JSON response
        try:
            response_data = response.json()
            print(f"\nResponse JSON: {json.dumps(response_data, indent=2)}")
            
            if response_data.get('success'):
                print("✅ JSON API Login successful!")
                
                # Test session cookies
                if response.cookies:
                    print(f"\nSession cookies received: {list(response.cookies.keys())}")
                    
                    # Test accessing protected endpoint
                    home_url = "http://127.0.0.1:8001/"
                    home_response = requests.get(home_url, cookies=response.cookies)
                    
                    if home_response.status_code == 200:
                        print("✅ Successfully accessed protected endpoint!")
                    else:
                        print(f"❌ Failed to access protected endpoint: {home_response.status_code}")
                
            else:
                print(f"❌ JSON API Login failed: {response_data.get('error', 'Unknown error')}")
                
        except json.JSONDecodeError:
            print(f"❌ Response is not valid JSON: {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")

if __name__ == "__main__":
    test_json_login()
