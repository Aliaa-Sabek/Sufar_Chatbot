#!/usr/bin/env python3
"""
Test script to verify the Sufar Chatbot is properly configured and working.
Run this before starting the Flask server.
"""

import os
import sys
import json
from dotenv import load_dotenv

def check_configuration():
    """Check if the project is properly configured"""
    print("\n" + "="*60)
    print("SUFAR CHATBOT - CONFIGURATION TEST")
    print("="*60 + "\n")
    
    # Change to script directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    
    # Load environment variables
    load_dotenv()
    
    errors = []
    warnings = []
    
    # 1. Check API Key
    print("1. Checking Groq API Key...")
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    
    if not api_key or api_key == "gsk_xxxxxxxxxxxxxxxxxxxxxxxx":
        errors.append("Groq API key not configured in .env")
        print("   [ERROR] API key missing or placeholder value")
    else:
        print(f"   [OK] API key found: {api_key[:10]}...{api_key[-4:]}")
    
    # 2. Check required files
    print("\n2. Checking project files...")
    required_files = {
        "intents.json": "Intent patterns database",
        "data.pth": "Trained model data (optional)",
        ".env": "Environment configuration"
    }
    
    for filename, description in required_files.items():
        if os.path.exists(filename):
            print(f"   [OK] {filename:20} - {description}")
        else:
            if "optional" in description:
                warnings.append(f"{filename} not found (optional)")
            else:
                errors.append(f"{filename} not found")
            print(f"   [MISS] {filename:20} - {description}")
    
    # 3. Check Python imports
    print("\n3. Checking Python dependencies...")
    required_modules = {
        "flask": "Web framework",
        "flask_cors": "CORS support",
        "groq": "Groq client",
        "dotenv": "Environment variables",
    }
    
    for module_name, description in required_modules.items():
        try:
            __import__(module_name)
            print(f"   [OK] {module_name:20} - {description}")
        except ImportError:
            errors.append(f"Missing module: {module_name}")
            print(f"   [ERROR] {module_name:20} - {description}")
    
    # 4. Summary
    print("\n" + "="*60)
    if errors:
        print(f"RESULT: FAILED - {len(errors)} error(s)")
        print("="*60)
        for i, error in enumerate(errors, 1):
            print(f"\n{i}. ERROR: {error}")
        return False
    else:
        print("RESULT: SUCCESS - All systems ready")
        if warnings:
            print(f"({len(warnings)} warning(s))")
        print("="*60)
        if warnings:
            for i, warning in enumerate(warnings, 1):
                print(f"\n{i}. WARNING: {warning}")
        return True

def test_chat():
    """Test the chat functionality"""
    print("\n" + "="*60)
    print("TESTING CHAT FUNCTIONALITY")
    print("="*60 + "\n")
    
    try:
        from chat import get_response
        
        # Test with Arabic
        print("Testing Arabic input...")
        response = get_response("مرحبا")
        print(f"Input: مرحبا")
        print(f"Response: {response[:100]}...")
        
        print("\n[OK] Chat function works!")
        return True
    except Exception as e:
        print(f"[ERROR] Chat test failed: {str(e)}")
        return False

if __name__ == "__main__":
    configured = check_configuration()
    
    if configured:
        print("\nWould you like to test chat functionality? (requires valid API key)")
        response = input("Type 'yes' to test: ").strip().lower()
        if response == 'yes':
            test_chat()
        
        print("\n" + "="*60)
        print("To start the Flask server, run:")
        print("  python app.py")
        print("\nThe server will be available at:")
        print("  http://localhost:5000")
        print("\nAPI endpoint: POST /predict")
        print("  Example: curl -X POST http://localhost:5000/predict \\")
        print("           -H 'Content-Type: application/json' \\")
        print("           -d '{\"message\": \"hello\"}'")
        print("="*60 + "\n")
    else:
        print("\nPlease fix the errors above before running the app.")
        sys.exit(1)
