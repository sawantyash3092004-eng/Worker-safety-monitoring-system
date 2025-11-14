#!/usr/bin/env python3
"""
Google Gemini API Terminal Chat
Test and interact with Google's Gemini LLM via terminal
"""

import requests
import json
import sys

# Your API key
API_KEY = "AIzaSyAgDVVytyXui0ssxdZbGFgYZPhATor5tCk"
API_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash-exp:generateContent?key={API_KEY}"

def test_api_key():
    """Test if the API key is valid"""
    print("Testing API key...")
    
    test_payload = {
        "contents": [{
            "parts": [{
                "text": "Say 'Hello, API is working!' if you can read this."
            }]
        }]
    }
    
    try:
        response = requests.post(API_URL, json=test_payload, timeout=10)
        
        if response.status_code == 200:
            print("✓ API key is valid!")
            data = response.json()
            if 'candidates' in data and len(data['candidates']) > 0:
                text = data['candidates'][0]['content']['parts'][0]['text']
                print(f"✓ Response: {text}\n")
                return True
            else:
                print("✗ Unexpected response format")
                return False
        else:
            print(f"✗ API key test failed!")
            print(f"Status code: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"✗ Error testing API: {e}")
        return False

def chat_with_gemini(prompt):
    """Send a prompt to Gemini and get response"""
    payload = {
        "contents": [{
            "parts": [{
                "text": prompt
            }]
        }]
    }
    
    try:
        response = requests.post(API_URL, json=payload, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            if 'candidates' in data and len(data['candidates']) > 0:
                return data['candidates'][0]['content']['parts'][0]['text']
            else:
                return "Error: Unexpected response format"
        else:
            return f"Error: API returned status {response.status_code}\n{response.text}"
            
    except Exception as e:
        return f"Error: {e}"

def main():
    """Main chat loop"""
    print("=" * 60)
    print("Google Gemini Terminal Chat")
    print("=" * 60)
    print()
    
    # Test the API key first
    if not test_api_key():
        print("Exiting due to API key validation failure.")
        sys.exit(1)
    
    print("Chat started! Type 'quit', 'exit', or 'q' to end the session.")
    print("-" * 60)
    print()
    
    while True:
        try:
            # Get user input
            user_input = input("You: ").strip()
            
            # Check for exit commands
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("\nGoodbye!")
                break
            
            # Skip empty inputs
            if not user_input:
                continue
            
            # Get response from Gemini
            print("\nGemini: ", end="", flush=True)
            response = chat_with_gemini(user_input)
            print(response)
            print()
            
        except KeyboardInterrupt:
            print("\n\nChat interrupted. Goodbye!")
            break
        except Exception as e:
            print(f"\nError: {e}")
            print()

if __name__ == "__main__":
    main()