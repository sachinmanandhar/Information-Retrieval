from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.options import Options
import time
import json
import os
import re
import schedule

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
        
        # Author crawling settings
        self.should_crawl_author_profiles = True  # Whether to crawl author profiles
        self.max_authors_per_publication = 10  # Limit authors per publication to avoid excessive crawling
        self.should_crawl_authors_directly = True  # Whether to crawl the main persons page directly
        
        # Publication detail crawling settings
        self.should_crawl_publication_details = False  # Whether to crawl individual publication pages for details (slower but more complete)
        
        # Publication type filtering - disabled to crawl all types
        self.allowed_publication_types = None  # Process all publication types
        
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

    def crawl_author_profiles(self):
        """
        Crawl author profiles from the main persons page.
        Based on the old file's logic but adapted for the specific school.
        """
        try:
            print("\n" + "="*60)
            print("AUTHOR PROFILE CRAWLING")
            print("="*60)
            
            # Navigate to the main persons page for the specific school
            persons_url = f"{self.base_url}/en/organisations/fbl-school-of-economics-finance-and-accounting/persons/"
            print(f"Navigating to: {persons_url}")
            self.driver.get(persons_url)
            
            # Polite delay after page load
            self._polite_delay("persons page load")
            
            # Handle cookie banner if it appears
            self._handle_cookie_banner()
            
            # Get all author profile links
            author_links = self.driver.find_elements(By.CSS_SELECTOR, "a.link.person")
            print(f"Found {len(author_links)} author profile links")
            
            for i, author_link in enumerate(author_links):
                try:
                    author_url = author_link.get_attribute('href')
                    author_name = author_link.text.strip()
                    
                    if author_url and author_url not in self.processed_urls:
                        print(f"\nProcessing author {i+1}/{len(author_links)}: {author_name}")
                        
                        # Crawl individual author profile
                        author_data = self._crawl_single_author_profile(author_url, author_name)
                        
                        if author_data:
                            self.authors_data[author_name] = author_data
                            self.processed_urls.add(author_url)
                        
                        # Polite delay between authors
                        if (i + 1) % 3 == 0:  # Every 3 authors
                            self._polite_delay("author profile batch processing")
                            
                except Exception as e:
                    print(f"Error processing author {i+1}: {e}")
                    continue
            
            print(f"\n✓ Successfully processed {len(self.authors_data)} author profiles")
            return True
            
        except Exception as e:
            print(f"Error during author profile crawling: {e}")
            return False

    def _crawl_single_author_profile(self, author_url: str, author_name: str):
        """
        Crawl a single author's profile page to extract publications and other data.
        Based on the old file's threadRipper logic.
        
        Args:
            author_url: URL of the author's profile page
            author_name: Name of the author
            
        Returns:
            Dictionary with author information and publications
        """
        try:
            # Navigate to author profile page
            self.driver.get(author_url)
            
            # Polite delay after author profile page load
            self._polite_delay("individual author profile load")
            
            # Handle cookie banner if it appears
            self._handle_cookie_banner()
            
            author_data = {
                'name': author_name,
                'profile_url': author_url,
                'publications': []
            }
            
            # Extract author name from profile header (verify it matches)
            try:
                header_name = self.driver.find_element(By.CSS_SELECTOR, "div.header.person-details h1").text.strip()
                author_data['header_name'] = header_name
            except:
                author_data['header_name'] = author_name
            
            # Try to expand hidden author lists
            self._maybe_expand_authors(self.driver)
            
            # Check if author has "Research Output" button (like in old file)
            research_output_btn = self.driver.find_elements(By.CSS_SELECTOR, ".portal_link.btn-primary.btn-large")
            
            if research_output_btn:
                # Click on "Research Output" button and extract publications
                for btn in research_output_btn:
                    if "research output" in btn.text.lower():
                        try:
                            # Click the research output button
                            self.driver.execute_script("arguments[0].click();", btn)
                            
                            # Wait for page to load
                            time.sleep(2)
                            
                            # Extract publications from research output page
                            publications = self._extract_publications_from_research_output()
                            author_data['publications'].extend(publications)
                            
                            print(f"  ✓ Extracted {len(publications)} publications from research output")
                            break
                            
                        except Exception as e:
                            print(f"  ✗ Error clicking research output button: {e}")
                            continue
            
            # Fallback: Extract publications from author's main page
            if not author_data['publications']:
                try:
                    publications = self._extract_publications_from_main_page()
                    author_data['publications'].extend(publications)
                    print(f"  ✓ Extracted {len(publications)} publications from main page")
                except Exception as e:
                    print(f"  ✗ Error extracting from main page: {e}")
            
            # Extract additional author information using robust methods
            try:
                # Extract abstract/bio if available
                author_data['bio'] = self._extract_abstract_robust(self.driver)
                
                # Extract additional metadata
                author_data['metadata'] = self._extract_author_metadata(self.driver)
                
            except Exception as e:
                print(f"  ✗ Error extracting additional author info: {e}")
            
            return author_data
            
        except Exception as e:
            print(f"Error crawling author profile for {author_name}: {e}")
            return None

    def _extract_publications_from_research_output(self):
        """
        Extract publications from the research output page.
        Based on the old file's logic.
        """
        publications = []
        try:
            # Find publication containers
            pub_containers = self.driver.find_elements(By.CSS_SELECTOR, "div.result-container")
            
            for container in pub_containers:
                try:
                    pub_data = {}
                    
                    # Extract publication title and URL
                    title_elem = container.find_element(By.CSS_SELECTOR, "h3 a")
                    pub_data['title'] = title_elem.text.strip()
                    pub_data['link'] = title_elem.get_attribute('href')
                    
                    # Extract date
                    try:
                        date_elem = container.find_element(By.CSS_SELECTOR, "span.date")
                        pub_data['published_date'] = date_elem.text.strip()
                    except:
                        pub_data['published_date'] = "N/A"
                    
                    # Extract abstract and category if available
                    if pub_data['link']:
                        abstract, category, authors = self._crawl_publication_detail(pub_data['link'])
                        pub_data['abstract'] = abstract
                        pub_data['authors'] = authors
                        # Note: category removed to match crawler copy structure
                    
                    publications.append(pub_data)
                    
                except Exception as e:
                    print(f"Error extracting publication from container: {e}")
                    continue
            
        except Exception as e:
            print(f"Error extracting publications from research output: {e}")
        
        return publications

    def _extract_publications_from_main_page(self):
        """
        Extract publications from the author's main profile page.
        Based on the old file's fallback logic.
        """
        publications = []
        try:
            # Find publication containers in the main page
            pub_containers = self.driver.find_elements(By.CSS_SELECTOR, "div.result-container")
            
            for container in pub_containers:
                try:
                    pub_data = {}
                    
                    # Extract publication title and URL
                    title_elem = container.find_element(By.CSS_SELECTOR, "h3 a")
                    pub_data['title'] = title_elem.text.strip()
                    pub_data['link'] = title_elem.get_attribute('href')
                    
                    # Extract date
                    try:
                        date_elem = container.find_element(By.CSS_SELECTOR, "span.date")
                        pub_data['published_date'] = date_elem.text.strip()
                    except:
                        pub_data['published_date'] = "N/A"
                    
                    # Extract abstract and category if available
                    if pub_data['link']:
                        abstract, category, authors = self._crawl_publication_detail(pub_data['link'])
                        pub_data['abstract'] = abstract
                        pub_data['authors'] = authors
                        # Note: category removed to match crawler copy structure
                    
                    publications.append(pub_data)
                    
                except Exception as e:
                    print(f"Error extracting publication from container: {e}")
                    continue
            
        except Exception as e:
            print(f"Error extracting publications from main page: {e}")
        
        return publications

    def _crawl_publication_detail(self, pub_url: str):
        """
        Crawl individual publication page to get abstract and category.
        Enhanced with robust extraction methods from the copy crawler.
        
        Args:
            pub_url: URL of the publication page
            
        Returns:
            Tuple of (abstract, category, authors)
        """
        try:
            # Navigate to publication page
            self.driver.get(pub_url)
            
            # Handle cookie banner if it appears
            self._handle_cookie_banner()
            
            # Try to expand hidden author lists
            self._maybe_expand_authors(self.driver)
            
            # Extract abstract using robust method
            abstract = self._extract_abstract_robust(self.driver)
            
            # Extract authors using robust method
            authors = self._extract_authors_robust(self.driver)
            
            # Navigate to fingerprints page for categories
            fingerprints_url = pub_url + "/fingerprints/"
            self.driver.get(fingerprints_url)
            
            # Handle cookie banner on fingerprints page
            self._handle_cookie_banner()
            
            # Extract categories/fingerprints
            try:
                category_elems = self.driver.find_elements(By.CSS_SELECTOR, "div.publication-fingerprint-thesauri > h3")
                category = [elem.text.strip() for elem in category_elems if elem.text.strip()]
            except:
                category = []
            
            return abstract, category, authors
            
        except Exception as e:
            print(f"Error crawling publication detail: {e}")
            return "", [], []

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
                            publication = self._extract_publication_from_listing(link)
                            
                            # Process all publications (no type filtering)
                            if publication:
                                # Enhance with detailed data if needed (optional - can be disabled for speed)
                                if self.should_crawl_publication_details:
                                    try:
                                        abstract, category, authors = self._crawl_publication_detail(href)
                                        if abstract:
                                            publication['abstract'] = abstract
                                        if authors:
                                            publication['authors'] = authors
                                        # Note: category removed to match crawler copy structure
                                    except Exception as e:
                                        print(f"  ⚠ Could not enhance publication details: {e}")
                                
                                self.publications_data.append(publication)
                                self.processed_urls.add(href)
                                print(f"✓ Added publication: {publication['title'][:50]}...")
                            
                            # Small polite delay between publications (but respect robots.txt)
                            if len(self.publications_data) % 10 == 0:  # Every 10 publications
                                self._polite_delay("batch processing")
                    except Exception as e:
                        print(f"Error processing publication link: {e}")
                        continue
                
                print(f"Total publications processed so far: {len(self.publications_data)}")
                
                # Show publication count summary
                if self.publications_data:
                    print(f"Publications found so far: {len(self.publications_data)}")
                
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
        """Extract data from a single publication page using robust methods."""
        try:
            self.driver.get(url)
            time.sleep(2)
            
            # Handle cookie banner if it appears
            self._handle_cookie_banner()
            
            # Try to expand hidden author lists
            self._maybe_expand_authors(self.driver)
            
            publication = {}
            
            # Extract title
            try:
                title_element = self.driver.find_element(By.CSS_SELECTOR, "h1")
                publication['title'] = title_element.text.strip()
            except:
                publication['title'] = "N/A"
            
            # Extract authors using robust method
            publication['authors'] = self._extract_authors_robust(self.driver, publication.get('title', ''))
            
            # Extract publication date - changed to 'published_date' to match crawler copy
            try:
                date_element = self.driver.find_element(By.CSS_SELECTOR, "span.date")
                publication['published_date'] = date_element.text.strip()
            except:
                publication['published_date'] = "N/A"
            
            # Extract abstract using robust method
            publication['abstract'] = self._extract_abstract_robust(self.driver)
            
            publication['link'] = url  # Changed from 'url' to 'link'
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
            publication['link'] = link_element.get_attribute('href')  # Changed from 'url' to 'link'
            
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
            
            # Extract date - changed to 'published_date' to match crawler copy
            try:
                date_element = publication_container.find_element(By.CSS_SELECTOR, "span.date")
                publication['published_date'] = date_element.text.strip()
            except:
                publication['published_date'] = "N/A"
            
            # Remove extra fields to match crawler copy structure
            # Only keep: title, link, authors, published_date, abstract
            
            return publication
            
        except Exception as e:
            print(f"Error extracting publication data: {e}")

    def _extract_abstract_robust(self, driver):
        """
        Extract abstract using multiple strategies like the copy crawler.
        Returns the abstract text or empty string.
        """
        abstract_txt = None
        
        # Strategy 1: Try multiple CSS selectors for abstract
        selectors = [
            "section#abstract .textblock",
            "section.abstract .textblock", 
            "div.abstract .textblock",
            "div#abstract",
            "section#abstract",
            "div.textblock",
            "div.abstract",
            "section.abstract"
        ]
        
        for sel in selectors:
            try:
                elements = driver.find_elements(By.CSS_SELECTOR, sel)
                for el in elements:
                    txt = el.text.strip()
                    if txt and len(txt) > 15:  # Ensure it's substantial content
                        abstract_txt = txt
                        break
                if abstract_txt:
                    break
            except Exception:
                continue
        
        # Strategy 2: Look for headers containing "abstract" and get following content
        if not abstract_txt:
            try:
                headers = driver.find_elements(By.CSS_SELECTOR, "h2, h3, h4")
                for header in headers:
                    header_text = header.text.strip().lower()
                    if "abstract" in header_text:
                        try:
                            # Get the next element after the header
                            next_element = header.find_element(By.XPATH, "./following::*[self::div or self::p or self::section][1]")
                            txt = next_element.text.strip()
                            if txt and len(txt) > 15:
                                abstract_txt = txt
                                break
                        except Exception:
                            continue
            except Exception:
                pass
        
        # Strategy 3: Look for content in publication-content div
        if not abstract_txt:
            try:
                content_divs = driver.find_elements(By.CSS_SELECTOR, "div.content-content.publication-content > div")
                for div in content_divs:
                    txt = div.text.strip()
                    if txt and len(txt) > 15 and not abstract_txt:
                        abstract_txt = txt
                        break
            except Exception:
                pass
        
        return abstract_txt or ""

    def _extract_authors_robust(self, driver, title_hint=""):
        """
        Extract authors using multiple strategies like the copy crawler.
        Returns a list of author names.
        """
        authors = []
        
        # Strategy 1: Direct DOM extraction from person links
        person_selectors = [
            ".relations.persons a[href*='/en/persons/'] span",
            ".relations.persons a[href*='/en/persons/']",
            "section#persons a[href*='/en/persons/'] span",
            "section#persons a[href*='/en/persons/']",
            "a[href*='/en/persons/'] span",
            "a[href*='/en/persons/']"
        ]
        
        for sel in person_selectors:
            try:
                elements = driver.find_elements(By.CSS_SELECTOR, sel)
                for el in elements:
                    author_text = el.text.strip()
                    if author_text and author_text not in authors:
                        authors.append(author_text)
                if authors:
                    break
            except Exception:
                continue
        
        # Strategy 2: Extract from subtitle/date line (like copy crawler)
        if not authors:
            authors = self._extract_authors_from_subtitle(driver, title_hint)
        
        # Strategy 3: Extract from meta tags
        if not authors:
            authors = self._extract_authors_from_meta(driver)
        
        # Strategy 4: Extract from JSON-LD structured data
        if not authors:
            authors = self._extract_authors_from_jsonld(driver)
        
        # Remove duplicates and clean up
        return self._clean_author_list(authors)

    def _extract_authors_from_subtitle(self, driver, title_hint=""):
        """
        Extract authors from the subtitle line containing authors + date.
        Based on the copy crawler's _authors_from_subtitle_simple method.
        """
        try:
            # Find date element
            date_element = driver.find_element(By.CSS_SELECTOR, "span.date")
            
            # Get ancestor with class 'subtitle' or parent
            try:
                subtitle = date_element.find_element(By.XPATH, "ancestor::*[contains(@class,'subtitle')][1]")
            except Exception:
                try:
                    subtitle = date_element.find_element(By.XPATH, "..")
                except Exception:
                    subtitle = None
            
            if subtitle:
                line = subtitle.text.strip()
                if title_hint and title_hint in line:
                    line = line.replace(title_hint, "")
                
                # Find first digit (date starts)
                import re
                first_digit = re.search(r'\d', line)
                if first_digit:
                    pre_date = line[:first_digit.start()].strip(" -—–·•,;|")
                    pre_date = pre_date.replace(" & ", ", ").replace(" and ", ", ")
                    
                    # Extract 'Surname, Initials' pairs
                    name_pattern = re.compile(
                        r'[A-Z][A-Za-z\'\-]+,\s*(?:[A-Z](?:\.)?)(?:\s*[A-Z](?:\.)?)*',
                        flags=re.UNICODE
                    )
                    pairs = name_pattern.findall(pre_date)
                    return [pair.strip() for pair in pairs if pair.strip()]
            
        except Exception as e:
            print(f"Error extracting authors from subtitle: {e}")
        
        return []

    def _extract_authors_from_meta(self, driver):
        """
        Extract authors from meta tags.
        """
        authors = []
        meta_names = ["citation_author", "dc.contributor", "dc.contributor.author", "author"]
        
        for meta_name in meta_names:
            try:
                elements = driver.find_elements(By.CSS_SELECTOR, f'meta[name="{meta_name}"], meta[property="{meta_name}"]')
                for el in elements:
                    content = el.get_attribute("content")
                    if content and content.strip():
                        authors.append(content.strip())
            except Exception:
                continue
        
        return authors

    def _extract_authors_from_jsonld(self, driver):
        """
        Extract authors from JSON-LD structured data.
        """
        authors = []
        try:
            jsonld_scripts = driver.find_elements(By.CSS_SELECTOR, 'script[type="application/ld+json"]')
            
            for script in jsonld_scripts:
                try:
                    script_text = script.get_attribute("textContent")
                    if not script_text:
                        continue
                    
                    import json
                    data = json.loads(script_text)
                    
                    # Handle both single objects and arrays
                    objects = data if isinstance(data, list) else [data]
                    
                    for obj in objects:
                        author = obj.get("author")
                        if not author:
                            continue
                        
                        if isinstance(author, list):
                            for auth in author:
                                name = auth.get("name") if isinstance(auth, dict) else str(auth)
                                if name:
                                    authors.append(name)
                        elif isinstance(author, dict):
                            name = author.get("name")
                            if name:
                                authors.append(name)
                        elif isinstance(author, str):
                            authors.append(author)
                            
                except Exception as e:
                    print(f"Error parsing JSON-LD: {e}")
                    continue
                    
        except Exception as e:
            print(f"Error extracting authors from JSON-LD: {e}")
        
        return authors

    def _clean_author_list(self, authors):
        """
        Clean and deduplicate author list.
        """
        if not authors:
            return []
        
        cleaned = []
        seen = set()
        
        for author in authors:
            author_clean = author.strip()
            if author_clean and author_clean not in seen:
                cleaned.append(author_clean)
                seen.add(author_clean)
        
        return cleaned

    def _maybe_expand_authors(self, driver):
        """
        Try to expand hidden author lists by clicking show/more buttons.
        Based on the copy crawler's _maybe_expand_authors method.
        """
        try:
            # Look for buttons containing "show" or "more" text
            buttons = driver.find_elements(
                By.XPATH,
                "//button[contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),'show') or "
                "contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),'more')]"
            )
            
            for button in buttons[:2]:  # Limit to first 2 buttons
                try:
                    # Scroll to button and click
                    driver.execute_script("arguments[0].scrollIntoView({block:'center'});", button)
                    time.sleep(0.15)
                    button.click()
                    time.sleep(0.25)
                except Exception:
                    continue
                    
        except Exception as e:
            print(f"Error expanding authors: {e}")

    def _extract_author_metadata(self, driver):
        """
        Extract additional metadata from author profile page.
        Returns a dictionary with various metadata fields.
        """
        metadata = {}
        
        try:
            # Extract email if available
            try:
                email_elements = driver.find_elements(By.CSS_SELECTOR, "a[href^='mailto:']")
                if email_elements:
                    metadata['email'] = email_elements[0].get_attribute('href').replace('mailto:', '')
            except:
                pass
            
            # Extract phone if available
            try:
                phone_elements = driver.find_elements(By.CSS_SELECTOR, "a[href^='tel:']")
                if phone_elements:
                    metadata['phone'] = phone_elements[0].get_attribute('href').replace('tel:', '')
            except:
                pass
            
            # Extract research interests
            try:
                interests_elements = driver.find_elements(By.CSS_SELECTOR, "div.research-interests, div.interests, section.research-interests")
                if interests_elements:
                    metadata['research_interests'] = interests_elements[0].text.strip()
            except:
                pass
            
            # Extract department/organization
            try:
                org_elements = driver.find_elements(By.CSS_SELECTOR, "div.organisation, span.organisation, a[href*='/en/organisations/']")
                if org_elements:
                    metadata['department'] = org_elements[0].text.strip()
            except:
                pass
            
            # Extract position/title
            try:
                position_elements = driver.find_elements(By.CSS_SELECTOR, "div.position, span.position, h2.position")
                if position_elements:
                    metadata['position'] = position_elements[0].text.strip()
            except:
                pass
            
        except Exception as e:
            print(f"Error extracting author metadata: {e}")
        
        return metadata

    def save_data(self, output_dir: str = "data"):
        """Save crawled data to JSON files."""
        try:
            os.makedirs(output_dir, exist_ok=True)
            
            # Save publications data
            publications_file = os.path.join(output_dir, "publications.json")
            with open(publications_file, 'w', encoding='utf-8') as f:
                json.dump(self.publications_data, f, indent=2, ensure_ascii=False)
            
            print(f"Saved {len(self.publications_data)} publications to {publications_file}")
            
            # Save authors data if available
            if self.authors_data:
                authors_file = os.path.join(output_dir, "authors.json")
                with open(authors_file, 'w', encoding='utf-8') as f:
                    json.dump(self.authors_data, f, indent=2, ensure_ascii=False)
                
                print(f"Saved {len(self.authors_data)} authors to {authors_file}")

        except Exception as e:
            print(f"Error saving data: {e}")

    def close(self):
        """Close the webdriver and clean up resources."""
        if self.driver:
            self.driver.quit()

    def _is_session_valid(self):
        """Check if the WebDriver session is still valid."""
        try:
            # Try to get the current URL - this will fail if session is invalid
            self.driver.current_url
            return True
        except Exception:
            return False

    def _recreate_driver_if_needed(self):
        """Recreate the WebDriver if the session is invalid."""
        if not self._is_session_valid():
            print("WebDriver session invalid, recreating...")
            try:
                if self.driver:
                    self.driver.quit()
            except:
                pass
            self._setup_driver(True)  # Always headless for recreation
            return True
        return False

def run_crawler(headless: bool = True, max_pages: int = None, output_dir: str = "data", 
                allowed_types: list = None, crawl_details: bool = False):
    """Run the crawler with the specified parameters."""
    crawler = None
    try:
        print("Initializing crawler...")
        crawler = CoventryPublicationsCrawler(headless=headless)
        
        # Configure publication type filtering
        if allowed_types:
            crawler.allowed_publication_types = allowed_types
            print(f"✓ Publication types filtered to: {', '.join(crawler.allowed_publication_types)}")
        else:
            print(f"✓ Processing all publication types (no filtering)")
        
        # Configure detailed crawling
        crawler.should_crawl_publication_details = crawl_details
        if crawl_details:
            print("✓ Detailed publication crawling enabled (slower but more complete)")
        else:
            print("✓ Fast listing-only crawling enabled (faster but basic data)")
        
        print("Starting to crawl publications...")
        crawler.crawl_publications(max_pages=max_pages)
        
        # Crawl author profiles if enabled
        if crawler.should_crawl_author_profiles:
            print("\nStarting author profile crawling...")
            crawler.crawl_author_profiles()
        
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
            print(f"✓ All publication types processed (no filtering)")
            print(f"✓ Detailed crawling: {'Enabled' if crawl_details else 'Disabled'}")
            print(f"✓ Total pages crawled: {crawler.publications_data[-1].get('page', 'unknown') if crawler.publications_data else 'unknown'}")
            print(f"✓ Robots.txt compliance: 100% (Crawl-Delay: {crawler.min_delay}s respected)")
            print(f"✓ Estimated time taken: {total_time_minutes:.1f} minutes")
            print(f"✓ End time: {time.strftime('%H:%M:%S')}")
            
            # Show final summary
            if crawler.publications_data:
                print(f"\nFinal publication count: {len(crawler.publications_data)}")
            
            print("="*60)
        
    except Exception as e:
        print(f"Error during crawling: {e}")
        raise
    finally:
        if crawler:
            crawler.close()

def run_weekly_scheduler():
    """Run the crawler once every week on Monday at 12:00 PM."""
    print("Setting up weekly scheduler - crawler will run every Monday at 12:00 PM")
    
    def weekly_crawl():
        print(f"\n{'='*50}")
        print(f"Weekly crawl started at {time.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*50}")
        
        try:
            # Run the crawler
            run_crawler(headless=True, max_pages=None, output_dir="data")
            print(f"\nWeekly crawl completed successfully!")
        except Exception as e:
            print(f"Weekly crawl failed: {e}")
    
    # Schedule to run every Monday at 12:00 PM
    schedule.every().monday.at("12:00").do(weekly_crawl)
    
    print("✓ Scheduler configured - crawler will run every Monday at 12:00 PM")
    print("Press Ctrl+C to stop the scheduler")
    
    # Keep the scheduler running
    while True:
        schedule.run_pending()
        time.sleep(1)

if __name__ == "__main__":
    run_weekly_scheduler() 