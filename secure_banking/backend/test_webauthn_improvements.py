#!/usr/bin/env python3
"""
Test script to verify WebAuthn improvements in the secure banking application.
This script tests the enhanced error handling and compatibility checks.
"""

import requests
import json
import sys

def test_webauthn_compatibility_page():
    """Test the WebAuthn compatibility test page"""
    print("Testing WebAuthn compatibility page...")
    try:
        response = requests.get('http://127.0.0.1:8000/test-webauthn/')
        if response.status_code == 200:
            print("✅ WebAuthn compatibility page is accessible")
            if 'WebAuthn Fingerprint Login Compatibility Test' in response.text:
                print("✅ Page content is correct")
                return True
            else:
                print("❌ Page content is incorrect")
                return False
        else:
            print(f"❌ WebAuthn compatibility page returned status {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error accessing WebAuthn compatibility page: {e}")
        return False

def test_login_page_webauthn_features():
    """Test that the login page has WebAuthn features"""
    print("\nTesting login page WebAuthn features...")
    try:
        response = requests.get('http://127.0.0.1:8000/accounts/login/')
        if response.status_code == 200:
            print("✅ Login page is accessible")
            
            # Check for fingerprint login button
            if 'fingerprint-login-btn' in response.text:
                print("✅ Fingerprint login button is present")
            else:
                print("❌ Fingerprint login button is missing")
                return False
            
            # Check for improved error handling
            if 'NotAllowedError' in response.text:
                print("✅ Enhanced error handling for NotAllowedError is present")
            else:
                print("❌ Enhanced error handling for NotAllowedError is missing")
                return False
            
            if 'NotSupportedError' in response.text:
                print("✅ Enhanced error handling for NotSupportedError is present")
            else:
                print("❌ Enhanced error handling for NotSupportedError is missing")
                return False
            
            if 'SecurityError' in response.text:
                print("✅ Enhanced error handling for SecurityError is present")
            else:
                print("❌ Enhanced error handling for SecurityError is missing")
                return False
            
            # Check for WebAuthn compatibility checks
            if 'PublicKeyCredential' in response.text:
                print("✅ WebAuthn compatibility checks are present")
            else:
                print("❌ WebAuthn compatibility checks are missing")
                return False
            
            # Check for secure context validation
            if 'isSecureContext' in response.text:
                print("✅ Secure context validation is present")
            else:
                print("❌ Secure context validation is missing")
                return False
            
            # Check for username validation
            if 'usernameInput.value.trim()' in response.text:
                print("✅ Username input validation is present")
            else:
                print("❌ Username input validation is missing")
                return False
            
            return True
        else:
            print(f"❌ Login page returned status {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error accessing login page: {e}")
        return False

def test_fingerprint_status_endpoint():
    """Test the fingerprint status check endpoint"""
    print("\nTesting fingerprint status endpoint...")
    try:
        response = requests.get('http://127.0.0.1:8000/fingerprint/check/testuser/')
        if response.status_code == 200:
            print("✅ Fingerprint status endpoint is accessible")
            try:
                data = response.json()
                if 'registered' in data and 'enabled' in data:
                    print("✅ Endpoint returns valid JSON response")
                    return True
                else:
                    print("❌ Endpoint response format is incorrect")
                    return False
            except json.JSONDecodeError:
                print("❌ Endpoint response is not valid JSON")
                return False
        else:
            print(f"❌ Fingerprint status endpoint returned status {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error accessing fingerprint status endpoint: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Starting WebAuthn improvements test suite...\n")
    
    tests = [
        test_webauthn_compatibility_page,
        test_login_page_webauthn_features,
        test_fingerprint_status_endpoint
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()  # Add spacing between tests
    
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All WebAuthn improvements are working correctly!")
        return 0
    else:
        print("❌ Some tests failed. Please check the implementation.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
