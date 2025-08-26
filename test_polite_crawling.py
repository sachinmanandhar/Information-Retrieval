#!/usr/bin/env python3
"""
Test script for Polite Coventry Publications Crawler
This will test crawling 2 pages to verify robots.txt compliance and polite behavior.
"""

from crawler import run_crawler

if __name__ == "__main__":
    print("Testing Coventry Publications Crawler - Polite Mode...")
    print("This will test crawling 2 pages to verify robots.txt compliance.")
    print("Expected behavior: 5-second delays between requests (Crawl-Delay: 5)")
    
    try:
        # Test with 2 pages to verify polite crawling
        run_crawler(headless=True, max_pages=2, output_dir="test_polite_crawling")
        print("\nPolite crawling test completed!")
        
    except Exception as e:
        print(f"Polite crawling test failed with error: {e}")
        import traceback
        traceback.print_exc() 