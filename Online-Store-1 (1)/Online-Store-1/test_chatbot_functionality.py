#!/usr/bin/env python3

import requests
import json

def test_chatbot_queries():
    """Test various chatbot queries to ensure it's working with products"""
    
    test_cases = [
        {
            "query": "What smart watches do you have?",
            "expected_keywords": ["smart watch", "$199.99", "fitness tracking"]
        },
        {
            "query": "Show me products under $50",
            "expected_keywords": ["$", "under", "50"]
        },
        {
            "query": "What's the cheapest product?",
            "expected_keywords": ["$", "cheap"]
        },
        {
            "query": "Tell me about Bluetooth products",
            "expected_keywords": ["bluetooth", "speaker", "keyboard"]
        },
        {
            "query": "What gaming products do you have?",
            "expected_keywords": ["gaming", "mouse", "headset"]
        }
    ]
    
    print("🧪 Testing Chatbot with Various Queries")
    print("=" * 50)
    
    for i, test in enumerate(test_cases, 1):
        print(f"\n{i}. Testing query: '{test['query']}'")
        
        try:
            response = requests.post('http://127.0.0.1:5000/chat', 
                                   json={'message': test['query']},
                                   timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                if 'response' in data:
                    bot_response = data['response'].lower()
                    print(f"   ✅ Response received ({len(data['response'])} chars)")
                    
                    # Check if response contains expected keywords
                    found_keywords = []
                    for keyword in test['expected_keywords']:
                        if keyword.lower() in bot_response:
                            found_keywords.append(keyword)
                    
                    if found_keywords:
                        print(f"   ✅ Contains expected keywords: {found_keywords}")
                    else:
                        print(f"   ⚠️  Missing expected keywords: {test['expected_keywords']}")
                    
                    # Show first part of response
                    print(f"   Response preview: {data['response'][:150]}...")
                else:
                    print(f"   ❌ No response field in data: {data}")
            else:
                print(f"   ❌ HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            print(f"   ❌ Error: {e}")

def test_server_health():
    """Test if the Flask server is responsive"""
    try:
        response = requests.get('http://127.0.0.1:5000/', timeout=5)
        if response.status_code == 200:
            print("✅ Server is running and responsive")
            return True
        else:
            print(f"❌ Server returned status {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Server health check failed: {e}")
        return False

if __name__ == "__main__":
    print("🔍 Comprehensive Chatbot Functionality Test")
    print("=" * 60)
    
    # First check if server is running
    print("\n🔥 Server Health Check")
    server_ok = test_server_health()
    
    if server_ok:
        test_chatbot_queries()
        print("\n🎉 All tests completed!")
    else:
        print("❌ Cannot proceed - server is not responding")
