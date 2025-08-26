#!/usr/bin/env python3
"""
Test script to verify pagination works correctly
This will test crawling just 2 pages to see if navigation works.
"""

from crawler import run_crawler

if __name__ == "__main__":
    print("Testing Coventry Publications Crawler Pagination...")
    print("This will crawl 2 pages to test if navigation between pages works.")
    
    try:
        # Test with just 2 pages to verify pagination
        run_crawler(headless=True, max_pages=2, output_dir="test_pagination")
        print("\nPagination test completed!")
        
    except Exception as e:
        print(f"Pagination test failed with error: {e}")
        import traceback
        traceback.print_exc() 