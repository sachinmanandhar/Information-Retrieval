#!/usr/bin/env python3
"""
Test script for the Document Classification API endpoints
"""

import requests
import json
import time

# API base URL
BASE_URL = "http://localhost:8000"

def test_classification_api():
    """Test the classification API endpoints"""
    
    print("Testing Document Classification API")
    print("=" * 50)
    
    # 1. Check API status
    print("\n1. Checking API status...")
    try:
        response = requests.get(f"{BASE_URL}/")
        if response.status_code == 200:
            print("✅ API is running")
            print(f"Available endpoints: {json.dumps(response.json()['endpoints'], indent=2)}")
        else:
            print(f"❌ API error: {response.status_code}")
            return
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to API. Make sure it's running on localhost:8000")
        return
    
    # 2. Check classifier status
    print("\n2. Checking classifier status...")
    response = requests.get(f"{BASE_URL}/classify/status")
    if response.status_code == 200:
        status = response.json()
        print(f"Classifier status: {status['status']}")
        if status['status'] == 'trained':
            print(f"Model info: {json.dumps(status['model_info'], indent=2)}")
    else:
        print(f"❌ Error checking status: {response.status_code}")
    
    # 3. Train the model
    print("\n3. Training the classification model...")
    training_params = {
        "use_nltk": True,
        "remove_stopwords": True,
        "use_stemming": False,
        "use_lemmatization": True,
        "test_size": 0.2,
        "random_state": 42
    }
    
    response = requests.post(f"{BASE_URL}/classify/train", params=training_params)
    if response.status_code == 200:
        result = response.json()
        print("✅ Model trained successfully!")
        print(f"Accuracy: {result['accuracy']:.4f}")
        print(f"Message: {result['message']}")
        print(f"Model info: {json.dumps(result['model_info'], indent=2)}")
    else:
        print(f"❌ Training failed: {response.status_code}")
        print(f"Error: {response.text}")
        return
    
    # 4. Test document classification
    print("\n4. Testing document classification...")
    
    test_documents = [
        "The government announced new policies to address climate change and environmental protection.",
        "The company reported record quarterly profits due to strong consumer demand.",
        "Medical researchers have discovered a promising new treatment for autoimmune diseases.",
        "The opposition parties criticized the government's handling of the economic crisis.",
        "Stock markets reached new highs as investors responded positively to earnings reports.",
        "Healthcare providers are adopting telemedicine technologies to improve patient access."
    ]
    
    for i, doc in enumerate(test_documents, 1):
        print(f"\n   Test Document {i}:")
        print(f"   Text: '{doc[:80]}{'...' if len(doc) > 80 else ''}'")
        
        response = requests.post(
            f"{BASE_URL}/classify/document", 
            params={"text": doc, "include_preprocessing": True}
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"   ✅ Predicted: {result['prediction']}")
            print(f"   Confidence: {result['confidence']:.3f}")
            print(f"   Probabilities:")
            for category, prob in result['probabilities'].items():
                print(f"     {category}: {prob:.3f}")
            if result.get('preprocessed_text'):
                print(f"   Preprocessed: '{result['preprocessed_text'][:80]}{'...' if len(result['preprocessed_text']) > 80 else ''}'")
        else:
            print(f"   ❌ Classification failed: {response.status_code}")
            print(f"   Error: {response.text}")
    
    # 5. Get important features
    print("\n5. Getting important features...")
    response = requests.get(f"{BASE_URL}/classify/features", params={"top_n": 5})
    if response.status_code == 200:
        result = response.json()
        print(f"✅ {result['message']}")
        print(f"Note: {result['note']}")
    else:
        print(f"❌ Feature analysis failed: {response.status_code}")
    
    # 6. Test with empty text
    print("\n6. Testing edge case - empty text...")
    response = requests.post(f"{BASE_URL}/classify/document", params={"text": ""})
    if response.status_code == 400:
        print("✅ Correctly rejected empty text")
    else:
        print(f"❌ Should have rejected empty text: {response.status_code}")
    
    # 7. Test without training
    print("\n7. Testing classification without training...")
    # Reset the classifier by creating a new instance
    global document_classifier
    document_classifier = None
    
    response = requests.post(f"{BASE_URL}/classify/document", params={"text": "test"})
    if response.status_code == 400:
        print("✅ Correctly rejected classification without training")
    else:
        print(f"❌ Should have rejected classification without training: {response.status_code}")
    
    print("\n" + "=" * 50)
    print("API testing completed!")

if __name__ == "__main__":
    print("Make sure the API server is running with: python backend/api.py")
    print("Then run this test script to verify the classification endpoints.")
    print()
    
    # Wait a moment for user to read instructions
    time.sleep(2)
    
    test_classification_api() 