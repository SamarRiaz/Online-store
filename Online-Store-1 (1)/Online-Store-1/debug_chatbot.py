#!/usr/bin/env python3

import json
import requests
import sys

def test_load_products():
    """Test if products are loading correctly"""
    try:
        with open('products.json', 'r') as f:
            products = json.load(f)
        print(f"✅ Products loaded successfully: {len(products)} products found")
        
        # Print first few products to verify
        for i, product in enumerate(products[:3]):
            print(f"   Product {i+1}: {product['name']} - ${product['price']}")
        
        return products
    except Exception as e:
        print(f"❌ Error loading products: {e}")
        return None

def test_products_context(products):
    """Test if product context is built correctly"""
    if not products:
        print("❌ No products to build context from")
        return
    
    products_context = "Here are the available products in our store:\n"
    for product in products:
        products_context += f"- {product['name']} (${product['price']:.2f}): {product['description']}\n"
    
    print(f"✅ Products context built: {len(products_context)} characters")
    print("First 200 characters of context:")
    print(products_context[:200] + "...")

def test_chat_endpoint():
    """Test the chat endpoint directly"""
    try:
        response = requests.post('http://127.0.0.1:5000/chat', 
                                json={'message': 'What headphones do you have?'},
                                timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            if 'response' in data:
                print("✅ Chat endpoint working")
                print(f"Response: {data['response'][:200]}...")
            else:
                print(f"❌ No response in data: {data}")
        else:
            print(f"❌ Chat endpoint returned status {response.status_code}")
            print(f"Response: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server. Make sure Flask app is running on http://127.0.0.1:5000")
    except Exception as e:
        print(f"❌ Error testing chat endpoint: {e}")

def main():
    print("🔍 Debugging Online Store Chatbot Issue")
    print("=" * 50)
    
    # Test 1: Check if products load
    print("\n1. Testing product loading...")
    products = test_load_products()
    
    # Test 2: Check product context building
    print("\n2. Testing product context building...")
    test_products_context(products)
    
    # Test 3: Test chat endpoint (only if server is running)
    print("\n3. Testing chat endpoint...")
    test_chat_endpoint()

if __name__ == "__main__":
    main()
