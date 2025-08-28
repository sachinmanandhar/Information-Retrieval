#!/usr/bin/env python3
"""
Test script for the Publications Search Engine
"""
import requests
import json

BASE_URL = "http://localhost:8000"

def test_search_engine():
    """Test the search engine endpoints"""
    
    print("Testing Publications Search Engine...")
    print("=" * 50)
    
    # Test search stats
    try:
        response = requests.get(f"{BASE_URL}/search/stats")
        print(f"✓ Search stats: {response.status_code}")
        stats = response.json()
        print(f"  Total publications: {stats['total_publications']}")
        print(f"  Vocabulary size: {stats['vocabulary_size']}")
        print(f"  Index built: {stats['index_built']}")
    except Exception as e:
        print(f"✗ Search stats failed: {e}")
    
    print()
    
    # Test basic search
    try:
        query = "machine learning"
        response = requests.get(f"{BASE_URL}/search?q={query}")
        print(f"✓ Search '{query}': {response.status_code}")
        data = response.json()
        print(f"  Results found: {data['search_stats']['total_results']}")
        
        if data['results']:
            first_result = data['results'][0]
            print(f"  Top result: {first_result['title'][:60]}...")
            print(f"  Relevance score: {first_result['relevance_score']}")
            print(f"  Rank: {first_result['rank']}")
    except Exception as e:
        print(f"✗ Basic search failed: {e}")
    
    print()
    
    # Test finance search
    try:
        query = "finance investment"
        response = requests.get(f"{BASE_URL}/search?q={query}")
        print(f"✓ Search '{query}': {response.status_code}")
        data = response.json()
        print(f"  Results found: {data['search_stats']['total_results']}")
        
        if data['results']:
            first_result = data['results'][0]
            print(f"  Top result: {first_result['title'][:60]}...")
            print(f"  Relevance score: {first_result['relevance_score']}")
    except Exception as e:
        print(f"✗ Finance search failed: {e}")
    
    print()
    
    # Test author search
    try:
        query = "Hassan"
        response = requests.get(f"{BASE_URL}/search?q={query}")
        print(f"✓ Search '{query}': {response.status_code}")
        data = response.json()
        print(f"  Results found: {data['search_stats']['total_results']}")
        
        if data['results']:
            first_result = data['results'][0]
            print(f"  Top result: {first_result['title'][:60]}...")
            print(f"  Authors: {', '.join(first_result['authors'])}")
    except Exception as e:
        print(f"✗ Author search failed: {e}")
    
    print()
    
    # Test with custom parameters
    try:
        query = "artificial intelligence"
        response = requests.get(f"{BASE_URL}/search?q={query}&top_k=10&min_similarity=0.05")
        print(f"✓ Custom search '{query}': {response.status_code}")
        data = response.json()
        print(f"  Results found: {data['search_stats']['total_results']}")
        print(f"  Max results: 10")
        print(f"  Min similarity: 0.05")
    except Exception as e:
        print(f"✗ Custom search failed: {e}")
    
    print()
    
    # Test empty query
    try:
        response = requests.get(f"{BASE_URL}/search?q=")
        print(f"✓ Empty query test: {response.status_code}")
        if response.status_code == 400:
            print("  ✓ Correctly rejected empty query")
        else:
            print("  ✗ Should have rejected empty query")
    except Exception as e:
        print(f"✗ Empty query test failed: {e}")

if __name__ == "__main__":
    print("Make sure the FastAPI server is running on http://localhost:8000")
    print("Run: python backend/api.py")
    print()
    
    test_search_engine() 