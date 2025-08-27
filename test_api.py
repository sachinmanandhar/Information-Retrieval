#!/usr/bin/env python3
"""
Test script for the Publications API
"""
import requests
import json

BASE_URL = "http://localhost:8000"

def test_api():
    """Test the API endpoints"""
    
    print("Testing Publications API...")
    print("=" * 50)
    
    # Test root endpoint
    try:
        response = requests.get(f"{BASE_URL}/")
        print(f"✓ Root endpoint: {response.status_code}")
        print(f"  Response: {response.json()}")
    except Exception as e:
        print(f"✗ Root endpoint failed: {e}")
    
    print()
    
    # Test health endpoint
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"✓ Health endpoint: {response.status_code}")
        print(f"  Response: {response.json()}")
    except Exception as e:
        print(f"✗ Health endpoint failed: {e}")
    
    print()
    
    # Test publications count
    try:
        response = requests.get(f"{BASE_URL}/publications/count")
        print(f"✓ Publications count: {response.status_code}")
        print(f"  Response: {response.json()}")
    except Exception as e:
        print(f"✗ Publications count failed: {e}")
    
    print()
    
    # Test paginated publications (first page)
    try:
        response = requests.get(f"{BASE_URL}/publications?page=1&size=5")
        print(f"✓ Publications (page 1, size 5): {response.status_code}")
        data = response.json()
        print(f"  Total publications: {data['pagination']['total']}")
        print(f"  Page: {data['pagination']['page']}/{data['pagination']['total_pages']}")
        print(f"  Publications returned: {len(data['publications'])}")
        
        # Show first publication
        if data['publications']:
            first_pub = data['publications'][0]
            print(f"  First publication: {first_pub['title'][:50]}...")
    except Exception as e:
        print(f"✗ Publications endpoint failed: {e}")
    
    print()
    
    # Test search functionality
    try:
        response = requests.get(f"{BASE_URL}/publications?search=finance&page=1&size=3")
        print(f"✓ Search 'finance': {response.status_code}")
        data = response.json()
        print(f"  Found {data['pagination']['total']} publications with 'finance'")
        print(f"  Publications returned: {len(data['publications'])}")
    except Exception as e:
        print(f"✗ Search failed: {e}")
    
    print()
    
    # Test author filter
    try:
        response = requests.get(f"{BASE_URL}/publications?author=Hassan&page=1&size=3")
        print(f"✓ Author filter 'Hassan': {response.status_code}")
        data = response.json()
        print(f"  Found {data['pagination']['total']} publications by authors with 'Hassan'")
        print(f"  Publications returned: {len(data['publications'])}")
    except Exception as e:
        print(f"✗ Author filter failed: {e}")
    
    print()
    
    # Test sorting
    try:
        response = requests.get(f"{BASE_URL}/publications?sort_by=title&sort_order=asc&page=1&size=3")
        print(f"✓ Sort by title (asc): {response.status_code}")
        data = response.json()
        print(f"  Publications returned: {len(data['publications'])}")
        if data['publications']:
            print(f"  First title: {data['publications'][0]['title'][:50]}...")
    except Exception as e:
        print(f"✗ Sorting failed: {e}")
    
    print()
    
    # Test individual publication
    try:
        response = requests.get(f"{BASE_URL}/publications/0")
        print(f"✓ Individual publication (ID 0): {response.status_code}")
        data = response.json()
        print(f"  Title: {data['title'][:50]}...")
        print(f"  Authors: {', '.join(data['authors'])}")
    except Exception as e:
        print(f"✗ Individual publication failed: {e}")

if __name__ == "__main__":
    print("Make sure the FastAPI server is running on http://localhost:8000")
    print("Run: python backend/api.py")
    print()
    
    test_api() 