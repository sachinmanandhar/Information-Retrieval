#!/usr/bin/env python3
"""
Comprehensive test script for Coventry Publications Crawler Pagination
This will test crawling 3 pages to verify pagination works with cookie handling.
"""

from crawler import run_crawler

if __name__ == "__main__":
    print("Testing Coventry Publications Crawler Complete Pagination...")
    print("This will crawl 3 pages to test if navigation between pages works with cookie handling.")
    
    try:
        # Test with 3 pages to verify pagination works completely
        run_crawler(headless=True, max_pages=3, output_dir="test_complete_pagination")
        print("\nComplete pagination test completed!")
        
    except Exception as e:
        print(f"Complete pagination test failed with error: {e}")
        import traceback
        traceback.print_exc() 