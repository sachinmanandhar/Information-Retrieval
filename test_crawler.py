#!/usr/bin/env python3
"""
Test script for the Coventry Publications Crawler
This will test the crawler with a small number of pages first.
"""

from crawler import run_crawler

if __name__ == "__main__":
    print("Testing Coventry Publications Crawler...")
    print("This will crawl the first 2 pages to test functionality.")
    
    try:
        # Test with just 2 pages first
        run_crawler(headless=True, max_pages=2, output_dir="test_data")
        print("\nTest completed successfully!")
        
    except Exception as e:
        print(f"Test failed with error: {e}")
        import traceback
        traceback.print_exc() 