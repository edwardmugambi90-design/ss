"""
SUPER INTELLIGENT ANTI-DETECTION SCRAPER
Uses cloudscraper + fake-useragent for maximum stealth
"""
import cloudscraper
from fake_useragent import UserAgent
import time
import random
from urllib.parse import quote_plus
from bs4 import BeautifulSoup

ua = UserAgent()

def create_stealth_scraper():
    """Create a cloudscraper instance with maximum anti-detection"""
    scraper = cloudscraper.create_scraper(
        browser={
            'browser': 'chrome',
            'platform': 'windows',
            'mobile': False
        }
    )
    # Override with ultra-realistic headers
    scraper.headers.update({
        'User-Agent': ua.random,
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
        'Accept-Encoding': 'gzip, deflate',
        'DNT': '1',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1'
    })
    return scraper

def scrape_duckduckgo_stealth(business_type, location):
    """Ultra-stealthy DuckDuckGo scraper"""
    print(f"  🕵️ STEALTH MODE: Scraping {business_type} in {location}")
    
    clients = []
    scraper = create_stealth_scraper()
    
    try:
        query = quote_plus(f"{business_type} {location}")
        url = f"https://html.duckduckgo.com/html/?q={query}"
        
        print(f"    → Fetching with cloudscraper...")
        # CRITICAL: Long delay BEFORE request
        time.sleep(random.uniform(3, 6))
        
        response = scraper.get(url, timeout=20)
        
        print(f"    ✓ Status: {response.status_code}, Size: {len(response.content)} bytes")
        
        if response.status_code != 200 or len(response.content) < 20000:
            print(f"    ⚠️ BLOCKED! Status {response.status_code}, trying alternative...")
            # Wait even longer and try again
            time.sleep(random.uniform(8, 12))
            
            # Create fresh scraper
            scraper = create_stealth_scraper()
            response = scraper.get(url, timeout=20)
            print(f"    → Retry: Status {response.status_code}, Size: {len(response.content)}")
        
        soup = BeautifulSoup(response.content, 'html.parser')
        results = soup.find_all('div', class_='result')
        
        print(f"    → Found {len(results)} results")
        
        for idx, result in enumerate(results[:5]):
            try:
                title_elem = result.find('a', class_='result__a')
                if not title_elem:
                    continue
                
                business_name = title_elem.get_text(strip=True)
                
                # Skip directories and aggregators
                skip_keywords = ['yelp', 'yellow pages', 'tripadvisor', 'google', 'facebook',
                                'directory', 'best', 'top', 'find']
                
                if any(kw in business_name.lower() for kw in skip_keywords):
                    continue
                
                if len(business_name) < 5:
                    continue
                
                print(f"      ✓ #{idx+1}: {business_name[:60]}")
                
                clients.append({
                    'business_name': business_name[:100],
                    'rating': 0.0,
                    'website': '',
                    'phone': '',
                    'email': '',
                    'address': location,
                    'source': 'DuckDuckGo Stealth',
                    'source_url': title_elem.get('href', ''),
                    'reviews_count': 0,
                    'negative_reviews_count': 0,
                    'has_social_media': False,
                    'social_platforms': [],
                    'social_media_links': {},
                    'online_mentions': 0,
                    'response_rate': 0,
                    'website_speed': 'Unknown',
                    'bing_intelligence': {},
                    'evidence_sources': []
                })
                
                if len(clients) >= 3:
                    break
                    
            except Exception as e:
                print(f"      ✗ Error parsing result: {e}")
                continue
        
    except Exception as e:
        print(f"    ✗ Scraping error: {e}")
    
    return clients
