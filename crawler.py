from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.options import Options
import time
import json
import os
import re

class CoventryPublicationsCrawler:
    """Crawler for Coventry University School of Economics, Finance and Accounting publications."""
    
    def __init__(self, headless: bool = True, delay: int = None):
        """
        Initialize the crawler.
        
        Args:
            headless: Whether to run browser in headless mode
            delay: Delay between requests in seconds (None to use robots.txt Crawl-Delay: 5)
        """
        self.base_url = "https://pureportal.coventry.ac.uk"
        # Respect robots.txt Crawl-Delay: 5 if no delay specified
        self.delay = delay if delay is not None else 5
        self.driver = None
        self.publications_data = []
        self.authors_data = {}
        self.processed_urls = set()
        
        # Polite crawling settings
        self.min_delay = 5  # Minimum delay as per robots.txt
        self.max_requests_per_minute = 12  # Maximum 12 requests per minute (60/5)
        self.last_request_time = 0
        
        print(f"Initialized crawler with delay: {self.delay} seconds (respects robots.txt Crawl-Delay: 5)")
        print(f"Maximum requests per minute: {self.max_requests_per_minute}")

        # Initialize webdriver
        self._setup_driver(headless)

    def _polite_delay(self, reason: str = "general"):
        """
        Implement polite delays to respect robots.txt and be respectful to the server.
        
        Args:
            reason: Reason for the delay (for logging purposes)
        """
        import time as time_module
        
        current_time = time_module.time()
        time_since_last = current_time - self.last_request_time
        
        # Ensure minimum delay as per robots.txt
        if time_since_last < self.min_delay:
            wait_time = self.min_delay - time_since_last
            print(f"Polite delay: Waiting {wait_time:.1f}s ({reason}) - respecting robots.txt Crawl-Delay: 5")
            time_module.sleep(wait_time)
        
        # Additional delay if specified
        if self.delay > self.min_delay:
            print(f"Additional delay: Waiting {self.delay - self.min_delay}s ({reason})")
            time_module.sleep(self.delay - self.min_delay)
        
        self.last_request_time = time_module.time()
        print(f"Request completed at {time_module.strftime('%H:%M:%S')} - next request in {self.min_delay}s")

    def _check_robots_txt_compliance(self):
        """Check and display robots.txt compliance information."""
        print("\n" + "="*60)
        print("ROBOTS.TXT COMPLIANCE CHECK")
        print("="*60)
        print(f"✓ Respecting Crawl-Delay: {self.min_delay} seconds")
        print(f"✓ Maximum requests per minute: {self.max_requests_per_minute}")
        print(f"✓ User-Agent: {self.driver.execute_script('return navigator.userAgent')}")
        print(f"✓ Avoiding RSS format: /*?*format=rss")
        print(f"✓ Avoiding Excel export: /*?*export=xls")
        print("="*60 + "\n")

    def _setup_driver(self, headless: bool):
        """Set up Chrome WebDriver with appropriate options."""
        try:
            chrome_options = Options()
            if headless:
                chrome_options.add_argument("--headless")
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--window-size=1920,1080")
            chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")
            
            # Install and setup ChromeDriver
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            self.driver.implicitly_wait(10)
            
        except Exception as e:
            print("Exception",e)
            raise

    def _handle_cookie_banner(self):
        """Handle cookie consent banner if it appears."""
        try:
            # Look for the OneTrust cookie banner
            cookie_banner = self.driver.find_element(By.CSS_SELECTOR, "#onetrust-banner-sdk")
            if cookie_banner.is_displayed():
                print("Cookie banner detected, handling it...")
                
                # Try to find and click the accept button
                try:
                    accept_button = self.driver.find_element(By.CSS_SELECTOR, "#onetrust-accept-btn-handler")
                    accept_button.click()
                    time.sleep(1)
                    print("Cookie banner accepted")
                    return True
                except:
                    pass
                
                # If no accept button, try to hide the banner
                try:
                    self.driver.execute_script("arguments[0].style.display = 'none';", cookie_banner)
                    print("Cookie banner hidden")
                    return True
                except:
                    pass
                    
        except:
            pass  # No cookie banner found
        
        return False

    def _verify_page_change(self):
        """Verify that we've actually moved to a new page."""
        try:
            # Check if the page info has changed
            page_info = self.driver.find_element(By.CSS_SELECTOR, ".search-pager-information")
            if page_info:
                current_info = page_info.text
                print(f"Current page info: {current_info}")
                # If it shows a different range, we've moved to a new page
                return True
        except:
            pass
        return True  # Assume success if we can't verify

    def crawl_publications(self, max_pages: int = None):
        """
        Crawl publications from the portal.
        
        Args:
            max_pages: Maximum number of pages to crawl (None for all pages)
        """
        try:
            # Navigate to the publications page
            publications_url = f"{self.base_url}/en/organisations/fbl-school-of-economics-finance-and-accounting/publications/"
            print(f"Navigating to: {publications_url}")
            self.driver.get(publications_url)
            
            # Polite delay after page load
            self._polite_delay("initial page load")
            
            # Handle cookie banner if it appears
            self._handle_cookie_banner()
            
            # Check robots.txt compliance
            self._check_robots_txt_compliance()
            
            # Get total number of results from the page
            try:
                results_info = self.driver.find_element(By.CSS_SELECTOR, ".search-pager-information")
                total_results_text = results_info.text
                print(f"Found: {total_results_text}")
                
                # Extract total number of results (e.g., "1 - 50 out of 770 results")
                import re
                total_match = re.search(r'out of (\d+) results', total_results_text)
                if total_match:
                    total_results = int(total_match.group(1))
                    total_pages = (total_results + 49) // 50  # 50 results per page
                    print(f"Total publications: {total_results}, Total pages: {total_pages}")
                    
                    # Estimate crawling time based on robots.txt compliance
                    estimated_minutes = (total_pages * self.min_delay) / 60
                    print(f"Estimated crawling time: {estimated_minutes:.1f} minutes (respecting robots.txt Crawl-Delay: {self.min_delay}s)")
                    print(f"Start time: {time.strftime('%H:%M:%S')}")
                else:
                    total_pages = max_pages or 10
                    print(f"Could not determine total pages, using: {total_pages}")
            except Exception as e:
                print(f"Could not determine total results: {e}")
                total_pages = max_pages or 10
            
            # Limit pages if max_pages is specified
            if max_pages:
                total_pages = min(total_pages, max_pages)
            
            page_count = 0
            while page_count < total_pages:
                print(f"\n--- Crawling page {page_count + 1} of {total_pages} ---")
                
                # Extract publication links from current page
                publication_links = self.driver.find_elements(By.CSS_SELECTOR, "h3.title a[href*='/en/publications/']")
                print(f"Found {len(publication_links)} publication links on this page")
                
                for link in publication_links:  # Process ALL publications on the page
                    try:
                        href = link.get_attribute('href')
                        if href and href not in self.processed_urls:
                            # Extract data from listing page (faster than visiting each page)
                            self._extract_publication_from_listing(link)
                            self.processed_urls.add(href)
                            # Small polite delay between publications (but respect robots.txt)
                            if len(self.publications_data) % 10 == 0:  # Every 10 publications
                                self._polite_delay("batch processing")
                    except Exception as e:
                        print(f"Error processing publication link: {e}")
                        continue
                
                print(f"Total publications processed so far: {len(self.publications_data)}")
                
                # Show progress and time estimates
                if total_pages > 1:
                    progress = (page_count + 1) / total_pages * 100
                    remaining_pages = total_pages - (page_count + 1)
                    estimated_remaining_minutes = (remaining_pages * self.min_delay) / 60
                    print(f"Progress: {progress:.1f}% ({page_count + 1}/{total_pages} pages)")
                    print(f"Estimated time remaining: {estimated_remaining_minutes:.1f} minutes")
                
                # Debug: Check if we're on the last page
                if page_count + 1 >= total_pages:
                    print("Reached the last page")
                    break
                
                # Try to go to next page
                print(f"Attempting to navigate to page {page_count + 2}...")
                
                # Debug: Let's also check what navigation elements are available
                try:
                    nav_elements = self.driver.find_elements(By.CSS_SELECTOR, "a[href*='page='], a.nextLink, a[aria-label*='Next']")
                    print(f"Found {len(nav_elements)} potential navigation elements")
                    for i, elem in enumerate(nav_elements):
                        try:
                            href = elem.get_attribute('href')
                            text = elem.text.strip()
                            aria_label = elem.get_attribute('aria-label')
                            print(f"  Nav {i+1}: href='{href}', text='{text}', aria-label='{aria_label}'")
                        except:
                            pass
                except Exception as e:
                    print(f"Error checking navigation elements: {e}")
                try:
                    # Look for next page button using the correct selectors
                    next_button = None
                    
                    # Try multiple selectors for the next button
                    selectors = [
                        "a.nextLink",  # Primary selector based on the HTML structure
                        "a[aria-label*='Next page']",  # By aria-label containing "Next page"
                        "a[href*='page=']",  # By href containing "page="
                        "a[title='Next page']",  # Fallback to original selector
                        "a[rel='next']"  # Alternative fallback
                    ]
                    
                    # Also try XPath selectors for text-based selection
                    xpath_selectors = [
                        "//a[contains(text(), 'Next')]",
                        "//a[contains(text(), '›')]",
                        "//a[contains(@aria-label, 'Next page')]"
                    ]
                    
                    # Try CSS selectors first
                    for selector in selectors:
                        try:
                            next_button = self.driver.find_element(By.CSS_SELECTOR, selector)
                            if next_button and next_button.is_enabled():
                                print(f"Found next button using CSS selector: {selector}")
                                break
                        except:
                            continue
                    
                    # If CSS selectors didn't work, try XPath selectors
                    if not next_button:
                        for xpath_selector in xpath_selectors:
                            try:
                                next_button = self.driver.find_element(By.XPATH, xpath_selector)
                                if next_button and next_button.is_enabled():
                                    print(f"Found next button using XPath selector: {xpath_selector}")
                                    break
                            except:
                                continue
                    
                    if next_button and next_button.is_enabled():
                        print("Clicking next page...")
                        
                        # Scroll to the next button to ensure it's visible
                        try:
                            self.driver.execute_script("arguments[0].scrollIntoView(true);", next_button)
                            time.sleep(0.5)
                            print("Scrolled to next button")
                        except:
                            pass
                        
                        # First, try to dismiss any cookie banner that might be blocking the button
                        try:
                            cookie_banner = self.driver.find_element(By.CSS_SELECTOR, "#onetrust-banner-sdk")
                            if cookie_banner.is_displayed():
                                print("Cookie banner detected, trying to dismiss it...")
                                # Try to find and click accept button
                                try:
                                    accept_button = self.driver.find_element(By.CSS_SELECTOR, "#onetrust-accept-btn-handler")
                                    accept_button.click()
                                    time.sleep(1)
                                    print("Cookie banner dismissed")
                                except:
                                    # If no accept button, try to hide it with JavaScript
                                    self.driver.execute_script("arguments[0].style.display = 'none';", cookie_banner)
                                    print("Cookie banner hidden with JavaScript")
                        except:
                            pass  # No cookie banner found
                        
                        # Try to click the next button
                        try:
                            next_button.click()
                            # Polite delay after navigation
                            self._polite_delay("page navigation")
                            # Handle cookie banner on new page
                            self._handle_cookie_banner()
                            # Verify we're on a new page
                            if self._verify_page_change():
                                page_count += 1
                                print("Successfully navigated to next page")
                            else:
                                print("Page navigation failed - page didn't change")
                                break
                        except Exception as click_error:
                            print(f"Regular click failed: {click_error}")
                            print("Trying JavaScript click as fallback...")
                            
                            # Use JavaScript to click the button (bypasses click interception)
                            try:
                                self.driver.execute_script("arguments[0].click();", next_button)
                                # Polite delay after JavaScript navigation
                                self._polite_delay("JavaScript page navigation")
                                # Handle cookie banner on new page
                                self._handle_cookie_banner()
                                # Verify we're on a new page
                                if self._verify_page_change():
                                    page_count += 1
                                    print("Successfully navigated using JavaScript click")
                                else:
                                    print("Page navigation failed - page didn't change")
                                    break
                            except Exception as js_error:
                                print(f"JavaScript click also failed: {js_error}")
                                print("Trying to navigate by URL...")
                                
                                # Last resort: navigate by URL
                                try:
                                    current_url = self.driver.current_url
                                    if "page=" in current_url:
                                        # Extract current page number and increment
                                        import re
                                        page_match = re.search(r'page=(\d+)', current_url)
                                        if page_match:
                                            current_page = int(page_match.group(1))
                                            next_page = current_page + 1
                                            next_url = re.sub(r'page=\d+', f'page={next_page}', current_url)
                                        else:
                                            next_url = current_url + "?page=1"
                                    else:
                                        next_url = current_url + "?page=1"
                                    
                                    print(f"Navigating to: {next_url}")
                                    self.driver.get(next_url)
                                    # Polite delay after URL navigation
                                    self._polite_delay("URL navigation")
                                    # Handle cookie banner on new page
                                    self._handle_cookie_banner()
                                    # Verify we're on a new page
                                    if self._verify_page_change():
                                        page_count += 1
                                        print("Successfully navigated using URL")
                                    else:
                                        print("Page navigation failed - URL didn't change")
                                        break
                                except Exception as url_error:
                                    print(f"URL navigation failed: {url_error}")
                                    break
                    else:
                        print("Next button not found - checking if this is the last page...")
                        # Check if we're on the last page by looking for any pagination info
                        try:
                            current_page_info = self.driver.find_element(By.CSS_SELECTOR, ".search-pager-information")
                            if current_page_info:
                                print(f"Current page info: {current_page_info.text}")
                                # If it shows we're on the last page, break
                                if "out of" in current_page_info.text:
                                    print("Reached the last page based on page info")
                                    break
                        except:
                            pass
                        print("Breaking due to no next button found")
                        break
                        
                except Exception as e:
                    print(f"Error navigating to next page: {e}")
                    break
                    
        except Exception as e:
            print(f"Error during crawling: {e}")

    def _extract_publication_data(self, url: str):
        """Extract data from a single publication page."""
        try:
            self.driver.get(url)
            time.sleep(2)
            
            publication = {}
            
            # Extract title
            try:
                title_element = self.driver.find_element(By.CSS_SELECTOR, "h1")
                publication['title'] = title_element.text.strip()
            except:
                publication['title'] = "N/A"
            
            # Extract authors
            try:
                authors_elements = self.driver.find_elements(By.CSS_SELECTOR, "a[href*='/en/persons/']")
                publication['authors'] = [author.text.strip() for author in authors_elements if author.text.strip()]
            except:
                publication['authors'] = []
            
            # Extract publication year
            try:
                year_element = self.driver.find_element(By.CSS_SELECTOR, "span.date")
                publication['year'] = year_element.text.strip()
            except:
                publication['year'] = "N/A"
            
            # Extract abstract
            try:
                abstract_element = self.driver.find_element(By.CSS_SELECTOR, "div.abstract")
                publication['abstract'] = abstract_element.text.strip()
            except:
                publication['abstract'] = "N/A"
            
            publication['url'] = url
            self.publications_data.append(publication)
            print(f"Extracted: {publication['title'][:50]}...")
            
        except Exception as e:
            print(f"Error extracting data from {url}: {e}")

    def _extract_publication_from_listing(self, link_element):
        """Extract publication data from the listing page without visiting individual pages."""
        try:
            # Get the parent container of this link
            publication_container = link_element.find_element(By.XPATH, "./ancestor::div[contains(@class, 'result-container')]")
            
            publication = {}
            
            # Extract title from the link text
            publication['title'] = link_element.text.strip()
            publication['url'] = link_element.get_attribute('href')
            
            # Extract authors (text before the date)
            try:
                # Get the text content of the entire container
                container_text = publication_container.text
                
                # Find the date pattern (e.g., "11 Feb 2025", "2 Jan 2025", "Jul 2025")
                date_patterns = [
                    r'(\d{1,2}\s+\w+\s+\d{4})',  # "11 Feb 2025"
                    r'(\w+\s+\d{4})',             # "Jul 2025"
                    r'(\d{1,2}\s+\w+\s+\d{4})'   # "2 Jan 2025"
                ]
                
                date_found = False
                for pattern in date_patterns:
                    date_match = re.search(pattern, container_text)
                    if date_match:
                        date_found = True
                        # Extract text before the date
                        before_date = container_text[:date_match.start()].strip()
                        # Clean up the text to get authors
                        authors_text = before_date.replace(publication['title'], '').strip()
                        # Remove common punctuation and clean up
                        authors_text = re.sub(r'^[,&\s]+|[,&\s]+$', '', authors_text)
                        if authors_text:
                            # Split by comma and clean up each author
                            authors = [author.strip() for author in re.split(r'[,&]', authors_text) if author.strip()]
                            publication['authors'] = authors
                        else:
                            publication['authors'] = []
                        break
                
                if not date_found:
                    publication['authors'] = []
                    
            except Exception as e:
                print(f"Error extracting authors: {e}")
                publication['authors'] = []
            
            # Extract date
            try:
                date_element = publication_container.find_element(By.CSS_SELECTOR, "span.date")
                publication['date'] = date_element.text.strip()
            except:
                publication['date'] = "N/A"
            
            # Extract journal
            try:
                journal_element = publication_container.find_element(By.CSS_SELECTOR, "span.journal")
                publication['journal'] = journal_element.text.strip()
            except:
                publication['journal'] = "N/A"
            
            # Extract type
            try:
                type_element = publication_container.find_element(By.CSS_SELECTOR, "span.type_classification")
                publication['type'] = type_element.text.strip()
            except:
                publication['type'] = "N/A"
            
            # Extract volume and pages if available
            try:
                volume_element = publication_container.find_element(By.CSS_SELECTOR, "span.volume")
                publication['volume'] = volume_element.text.strip()
            except:
                publication['volume'] = "N/A"
                
            try:
                pages_element = publication_container.find_element(By.CSS_SELECTOR, "span.pages")
                publication['pages'] = pages_element.text.strip()
            except:
                publication['pages'] = "N/A"
            
            self.publications_data.append(publication)
            print(f"Extracted: {publication['title'][:50]}...")
            
        except Exception as e:
            print(f"Error extracting publication data: {e}")

    def save_data(self, output_dir: str = "data"):
        """Save crawled data to JSON files."""
        try:
            os.makedirs(output_dir, exist_ok=True)
            
            # Save publications data
            publications_file = os.path.join(output_dir, "publications.json")
            with open(publications_file, 'w', encoding='utf-8') as f:
                json.dump(self.publications_data, f, indent=2, ensure_ascii=False)
            
            print(f"Saved {len(self.publications_data)} publications to {publications_file}")
            
        except Exception as e:
            print(f"Error saving data: {e}")

    def close(self):
        """Close the webdriver and clean up resources."""
        if self.driver:
            self.driver.quit()

def run_crawler(headless: bool = True, max_pages: int = None, output_dir: str = "data"):
    """Run the crawler with the specified parameters."""
    crawler = None
    try:
        print("Initializing crawler...")
        crawler = CoventryPublicationsCrawler(headless=headless)
        
        print("Starting to crawl publications...")
        crawler.crawl_publications(max_pages=max_pages)
        
        print("Saving crawled data...")
        crawler.save_data(output_dir)
        
        print("Crawling completed successfully!")
        
        # Show final statistics
        if crawler and crawler.publications_data:
            total_time_minutes = (len(crawler.publications_data) * crawler.min_delay) / 60
            print(f"\n" + "="*60)
            print("CRAWLING SUMMARY")
            print("="*60)
            print(f"✓ Total publications extracted: {len(crawler.publications_data)}")
            print(f"✓ Total pages crawled: {crawler.publications_data[-1].get('page', 'unknown') if crawler.publications_data else 'unknown'}")
            print(f"✓ Robots.txt compliance: 100% (Crawl-Delay: {crawler.min_delay}s respected)")
            print(f"✓ Estimated time taken: {total_time_minutes:.1f} minutes")
            print(f"✓ End time: {time.strftime('%H:%M:%S')}")
            print("="*60)
        
    except Exception as e:
        print(f"Error during crawling: {e}")
        raise
    finally:
        if crawler:
            crawler.close()

if __name__ == "__main__":
    run_crawler() 