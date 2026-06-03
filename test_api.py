#!/usr/bin/env python3
"""
Quick test script to verify API connectivity and response handling
"""
import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

print("[TEST] Starting API connectivity test...")
print(f"[TEST] Python version: {sys.version}")
print(f"[TEST] Current directory: {os.getcwd()}")

# Test .env loading
print("\n[TEST] Testing .env loading...")
try:
    from dotenv import load_dotenv
    print("[TEST] ✓ python-dotenv imported successfully")
except ImportError as e:
    print(f"[TEST] ✗ Failed to import dotenv: {e}")
    print("[TEST] Please run: pip install python-dotenv")
    sys.exit(1)

# Load env
load_dotenv()
print("[TEST] ✓ .env file loaded")

# Test config
print("\n[TEST] Testing config loading...")
try:
    from config.settings import GROQ_API_KEY, GROQ_MODEL
    print(f"[TEST] API Key present: {bool(GROQ_API_KEY)}")
    print(f"[TEST] Model: {GROQ_MODEL}")
    if not GROQ_API_KEY:
        print("[TEST] ✗ GROQ_API_KEY is empty!")
        sys.exit(1)
except Exception as e:
    print(f"[TEST] ✗ Failed to load config: {e}")
    sys.exit(1)

# Test Groq import
print("\n[TEST] Testing Groq import...")
try:
    from groq import Groq
    print("[TEST] ✓ Groq imported successfully")
except ImportError as e:
    print(f"[TEST] ✗ Failed to import Groq: {e}")
    print("[TEST] Please run: pip install groq")
    sys.exit(1)

# Test API connection
print("\n[TEST] Testing API connection...")
try:
    client = Groq(api_key=GROQ_API_KEY)
    
    # Simple test prompt
    test_prompt = "Return this JSON: {\"test\": \"success\", \"value\": 123}"
    
    print(f"[TEST] Sending test prompt...")
    message = client.messages.create(
        model=GROQ_MODEL,
        messages=[
            {
                "role": "user",
                "content": test_prompt
            }
        ],
        temperature=0.7,
        max_tokens=200,
    )
    
    response = message.content[0].text if message.content else "NO RESPONSE"
    print(f"[TEST] ✓ API responded successfully!")
    print(f"[TEST] Response preview: {response[:100]}...")
    
except Exception as e:
    print(f"[TEST] ✗ API call failed: {e}")
    sys.exit(1)

print("\n[TEST] ✓ All tests passed! API is working correctly.")
print("[TEST] You can now run the app with: streamlit run main.py")
