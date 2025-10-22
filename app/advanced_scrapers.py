"""
ADVANCED MULTI-ENGINE SCRAPER - 2025 Edition
Uses multiple less-restrictive search engines with maximum anti-detection

Search Engines (in order of preference):
1. Brave Search - Privacy-focused, less aggressive bot detection
2. Yandex - Russian search engine, different blocking patterns
3. DuckDuckGo - Already easier than Google/Bing
4. Mojeek - Independent search engine

Anti-Detection Techniques:
- Residential-quality browser fingerprinting
- Smart delay patterns (human-like)
- Session rotation
- Perfect header matching
- TLS fingerprint masking
"""

import requests
from bs4 import BeautifulSoup
import random
import time
from urllib.parse import quote_plus, unquote
from datetime import datetime
import hashlib

# Try to import advanced libraries
try:
    from fake_useragent import UserAgent
    ua = UserAgent()
    HAS_FAKE_UA = True
except:
    HAS_FAKE_UA = False
    ua = None

try:
    import cloudscraper
    HAS_CLOUDSCRAPER = True
except:
    HAS_CLOUDSCRAPER = False


class AntiDetectionHeaders:
    """Generate ultra-realistic browser headers with perfect fingerprint matching"""
    
    # Realistic browser profiles that match real users
    BROWSER_PROFILES = [
        {
            'name': 'Chrome_Windows',
            'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
            'sec_ch_ua': '"Google Chrome";v="131", "Chromium";v="131", "Not_A Brand";v="24"',
            'sec_ch_ua_platform': '"Windows"',
            'platform': 'Win32'
        },
        {
            'name': 'Chrome_Mac',
            'user_agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
            'sec_ch_ua': '"Google Chrome";v="131", "Chromium";v="131", "Not_A Brand";v="24"',
            'sec_ch_ua_platform': '"macOS"',
            'platform': 'MacIntel'
        },
        {
            'name': 'Firefox_Windows',
            'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:133.0) Gecko/20100101 Firefox/133.0',
            'sec_ch_ua': None,  # Firefox doesn't send these
            'sec_ch_ua_platform': None,
            'platform': 'Win32'
        },
        {
            'name': 'Safari_Mac',
            'user_agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.2 Safari/605.1.15',
            'sec_ch_ua': None,  # Safari doesn't send these
            'sec_ch_ua_platform': None,
            'platform': 'MacIntel'
        }
    ]
    
    @staticmethod
    def get_realistic_headers(referer=None, engine='brave'):
        """Generate headers that perfectly match a real browser"""
        profile = random.choice(AntiDetectionHeaders.BROWSER_PROFILES)
        
        # Use fake-useragent if available for even more realism
        if HAS_FAKE_UA and ua and random.random() > 0.3:
            try:
                profile['user_agent'] = ua.random
            except:
                pass
        
        headers = {
            'User-Agent': profile['user_agent'],
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
            'Accept-Language': random.choice(['en-US,en;q=0.9', 'en-GB,en;q=0.9', 'en-US,en;q=0.9,es;q=0.8']),
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none' if not referer else 'same-origin',
            'Sec-Fetch-User': '?1',
            'Cache-Control': random.choice(['max-age=0', 'no-cache']),
        }
        
        # Add Chrome-specific headers if using Chrome
        if 'Chrome' in profile['user_agent'] and 'Edg' not in profile['user_agent']:
            if profile['sec_ch_ua']:
                headers['sec-ch-ua'] = profile['sec_ch_ua']
                headers['sec-ch-ua-mobile'] = '?0'
                headers['sec-ch-ua-platform'] = profile['sec_ch_ua_platform']
        
        if referer:
            headers['Referer'] = referer
            
        return headers


class SmartDelay:
    """Human-like delay patterns with exponential backoff on errors"""
    
    @staticmethod
    def human_delay(min_sec=2, max_sec=5):
        """Random delay that mimics human reading/thinking time"""
        delay = random.uniform(min_sec, max_sec)
        time.sleep(delay)
        return delay
    
    @staticmethod
    def exponential_backoff(attempt, base_delay=2):
        """Exponential backoff for retries - looks more natural"""
        delay = base_delay * (2 ** attempt) + random.uniform(0, 2)
        time.sleep(delay)
        return delay
    
    @staticmethod
    def random_think_time():
        """Occasional longer delays like a human getting distracted"""
        if random.random() < 0.1:  # 10% chance
            delay = random.uniform(10, 20)
            time.sleep(delay)
            return delay
        return 0


class BraveSearchScraper:
    """Brave Search - Privacy-focused, less aggressive bot detection"""
    
    @staticmethod
    def search(query, max_results=10):
        """Search Brave - tends to be more forgiving than Google"""
        results = []
        try:
            SmartDelay.human_delay(3, 6)  # Longer delays
            
            # Brave search URL
            search_url = f"https://search.brave.com/search?q={quote_plus(query)}"
            
            headers = AntiDetectionHeaders.get_realistic_headers(engine='brave')
            
            # ALWAYS use cloudscraper if available
            if HAS_CLOUDSCRAPER:
                scraper = cloudscraper.create_scraper(
                    browser={
                        'browser': 'chrome',
                        'platform': 'windows',
                        'mobile': False
                    }
                )
                scraper.headers.update(headers)
                response = scraper.get(search_url, timeout=20)
            else:
                response = requests.get(search_url, headers=headers, timeout=20)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Brave uses different HTML structure
                # Try multiple selectors
                search_results = (
                    soup.find_all('div', class_='snippet') or
                    soup.find_all('div', attrs={'data-type': 'web'}) or
                    soup.find_all('div', class_='fdb')
                )
                
                for result in search_results[:max_results]:
                    try:
                        title_elem = result.find('a', class_='result-header') or result.find('a')
                        snippet_elem = result.find('p', class_='snippet-description') or result.find('p')
                        
                        if title_elem:
                            title = title_elem.get_text(strip=True)
                            url = title_elem.get('href', '')
                            snippet = snippet_elem.get_text(strip=True) if snippet_elem else ''
                            
                            if url and len(title) > 3:
                                results.append({
                                    'title': title,
                                    'url': url,
                                    'snippet': snippet,
                                    'source': 'Brave'
                                })
                    except Exception as e:
                        continue
                        
        except Exception as e:
            print(f"  Brave Search error: {e}")
        
        return results


class YandexScraper:
    """Yandex - Russian search engine with different blocking patterns"""
    
    @staticmethod
    def search(query, max_results=10):
        """Search Yandex - often more permissive for Western IPs"""
        results = []
        try:
            SmartDelay.human_delay(3, 6)  # Longer delays
            
            # Yandex search URL
            search_url = f"https://yandex.com/search/?text={quote_plus(query)}"
            
            headers = AntiDetectionHeaders.get_realistic_headers(engine='yandex')
            
            # ALWAYS use cloudscraper if available
            if HAS_CLOUDSCRAPER:
                scraper = cloudscraper.create_scraper(
                    browser={
                        'browser': 'chrome',
                        'platform': 'windows',
                        'mobile': False
                    }
                )
                scraper.headers.update(headers)
                response = scraper.get(search_url, timeout=20)
            else:
                response = requests.get(search_url, headers=headers, timeout=20)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Yandex HTML structure
                search_results = soup.find_all('li', class_='serp-item') or soup.find_all('div', class_='organic')
                
                for result in search_results[:max_results]:
                    try:
                        title_link = None
                        title_elem = result.find('a', class_='organic__url') or result.find('h2')
                        if title_elem:
                            title_link = title_elem.find('a') if title_elem.name != 'a' else title_elem
                            
                        snippet_elem = result.find('div', class_='organic__text') or result.find('div', class_='text-container')
                        
                        if title_link:
                            title = title_link.get_text(strip=True)
                            url = title_link.get('href', '')
                            snippet = snippet_elem.get_text(strip=True) if snippet_elem else ''
                            
                            if url and len(title) > 3:
                                results.append({
                                    'title': title,
                                    'url': url,
                                    'snippet': snippet,
                                    'source': 'Yandex'
                                })
                    except Exception as e:
                        continue
                        
        except Exception as e:
            print(f"  Yandex error: {e}")
        
        return results


class DuckDuckGoScraper:
    """Enhanced DuckDuckGo scraper with better anti-detection"""
    
    @staticmethod
    def search(query, max_results=10):
        """Search DuckDuckGo - still the most reliable"""
        results = []
        try:
            SmartDelay.human_delay(3, 6)  # Longer delays
            
            search_url = f"https://html.duckduckgo.com/html/?q={quote_plus(query)}"
            
            headers = AntiDetectionHeaders.get_realistic_headers(engine='ddg')
            
            # ALWAYS use cloudscraper if available, with fresh instance
            if HAS_CLOUDSCRAPER:
                scraper = cloudscraper.create_scraper(
                    browser={
                        'browser': 'chrome',
                        'platform': 'windows',
                        'mobile': False
                    }
                )
                scraper.headers.update(headers)
                response = scraper.get(search_url, timeout=20)
            else:
                # Fallback with fresh session
                session = requests.Session()
                response = session.get(search_url, headers=headers, timeout=20)
            
            # Check for valid response (DuckDuckGo pages should be >15000 bytes)
            if response.status_code == 200 and len(response.content) > 15000:
                soup = BeautifulSoup(response.content, 'html.parser')
                search_results = soup.find_all('div', class_='result')
                
                for result in search_results[:max_results]:
                    try:
                        title_elem = result.find('a', class_='result__a')
                        snippet_elem = result.find('a', class_='result__snippet')
                        
                        if title_elem:
                            title = title_elem.get_text(strip=True)
                            url = title_elem.get('href', '')
                            
                            # Decode DuckDuckGo redirect URLs
                            if url.startswith('//duckduckgo.com/l/?uddg='):
                                url_param = url.split('uddg=')[1].split('&')[0] if 'uddg=' in url else ''
                                url = unquote(url_param) if url_param else url
                            
                            snippet = snippet_elem.get_text(strip=True) if snippet_elem else ''
                            
                            if len(title) > 3:
                                results.append({
                                    'title': title,
                                    'url': url,
                                    'snippet': snippet,
                                    'source': 'DuckDuckGo'
                                })
                    except Exception as e:
                        continue
            else:
                print(f"  ⚠️ DDG blocked or empty: Status {response.status_code}, Size {len(response.content)} (need >15000)")
                # If blocked, wait longer before next attempt
                if len(response.content) < 10000:
                    print(f"  💤 Likely blocked by DDG, adding cooldown...")
                    SmartDelay.human_delay(10, 15)
                        
        except Exception as e:
            print(f"  DuckDuckGo error: {e}")
        
        return results


class MultiEngineSearcher:
    """Intelligent multi-engine search with automatic fallback"""
    
    # Engine priority order (most lenient first)
    ENGINES = [
        ('DuckDuckGo', DuckDuckGoScraper),
        ('Brave', BraveSearchScraper),
        ('Yandex', YandexScraper),
    ]
    
    @staticmethod
    def search(query, max_results=10, preferred_engine=None):
        """
        Search multiple engines with intelligent fallback
        Will try engines in order until results are found
        """
        print(f"  🔍 Multi-engine search: {query[:60]}...")
        
        engines = MultiEngineSearcher.ENGINES.copy()
        
        # If preferred engine specified, try it first
        if preferred_engine:
            for i, (name, scraper) in enumerate(engines):
                if name.lower() == preferred_engine.lower():
                    engines.insert(0, engines.pop(i))
                    break
        
        # Try each engine until we get results
        for engine_name, engine_scraper in engines:
            try:
                print(f"    → Trying {engine_name}...")
                results = engine_scraper.search(query, max_results)
                
                if results and len(results) > 0:
                    print(f"    ✓ {engine_name} returned {len(results)} results")
                    return results
                else:
                    print(f"    ⚠ {engine_name} returned no results, trying next...")
                    SmartDelay.human_delay(1, 2)  # Small delay before trying next engine
                    
            except Exception as e:
                print(f"    ✗ {engine_name} failed: {e}")
                continue
        
        print(f"    ✗ All engines failed for query: {query[:60]}")
        return []
    
    @staticmethod
    def deep_business_search(business_name, location):
        """
        Deep search for business vulnerabilities using multiple engines
        More reliable than single-engine approach
        """
        print(f"  🎯 Deep business analysis: {business_name} in {location}")
        
        vulnerability_data = {
            'negative_reviews': [],
            'customer_complaints': [],
            'website_issues': [],
            'seo_problems': [],
            'competitor_advantages': [],
            'marketing_gaps': [],
            'service_problems': [],
            'website_found': False,
            'website_url': '',
            'social_media': [],
            'social_media_links': {},
            'mentions': 0,
            'vulnerability_score': 0,
            'evidence_sources': []
        }
        
        # Search queries to find vulnerabilities
        search_queries = [
            (f'"{business_name}" {location} complaints problems', 'customer_complaints'),
            (f'"{business_name}" {location} bad review negative', 'negative_reviews'),
            (f'"{business_name}" {location} website', 'website_issues'),
            (f'"{business_name}" {location} social media', 'marketing_gaps'),
        ]
        
        negative_keywords = {
            'customer_complaints': ['complaint', 'problem', 'issue', 'concern', 'frustrated', 'angry', 'upset'],
            'negative_reviews': ['terrible', 'awful', 'horrible', 'worst', 'bad', 'poor', 'disappointing', '1 star', '2 star'],
            'website_issues': ['slow', 'broken', 'outdated', 'old website', 'no website', 'poor website'],
            'service_problems': ['rude', 'unprofessional', 'late', 'delayed', 'never responded', 'ignored']
        }
        
        try:
            # Run targeted searches
            for query_text, category in search_queries:
                SmartDelay.random_think_time()  # Occasional longer delay
                
                results = MultiEngineSearcher.search(query_text, max_results=15)
                
                for result in results:
                    snippet = result.get('snippet', '')
                    url = result.get('url', '')
                    title = result.get('title', '')
                    
                    text_lower = (snippet + ' ' + title).lower()
                    
                    if len(snippet) > 30 and business_name.lower() in text_lower:
                        for keyword in negative_keywords.get(category, []):
                            if keyword in text_lower:
                                evidence_item = {
                                    'quote': snippet[:250],
                                    'source_url': url if url.startswith('http') else '',
                                    'source_domain': result.get('source', 'Unknown'),
                                    'found_date': datetime.now().strftime('%Y-%m-%d'),
                                    'keyword_matched': keyword,
                                    'evidence_type': 'search_result',
                                    'verification_status': 'found'
                                }
                                
                                vulnerability_data[category].append(evidence_item)
                                vulnerability_data['vulnerability_score'] += 5
                                vulnerability_data['evidence_sources'].append({
                                    'type': category.replace('_', ' ').title(),
                                    'evidence': evidence_item
                                })
                                break
                        
                        if len(vulnerability_data[category]) >= 3:
                            break
            
            # General search for website and social media
            SmartDelay.human_delay(2, 4)
            general_results = MultiEngineSearcher.search(f'"{business_name}" {location}', max_results=20)
            
            all_text = ' '.join([r.get('snippet', '') + ' ' + r.get('title', '') for r in general_results])
            vulnerability_data['mentions'] = all_text.lower().count(business_name.lower())
            
            # Find social media and website
            social_found = set()
            for result in general_results:
                url = result.get('url', '').lower()
                
                if 'facebook.com' in url:
                    social_found.add('Facebook')
                    if business_name.lower().replace(' ', '') in url:
                        vulnerability_data['social_media_links']['Facebook'] = result.get('url', '')
                elif 'instagram.com' in url:
                    social_found.add('Instagram')
                    if business_name.lower().replace(' ', '') in url:
                        vulnerability_data['social_media_links']['Instagram'] = result.get('url', '')
                elif 'twitter.com' in url or 'x.com' in url:
                    social_found.add('Twitter')
                elif 'linkedin.com' in url:
                    social_found.add('LinkedIn')
                
                # Find website
                if business_name.lower().replace(' ', '') in url:
                    if not any(x in url for x in ['yelp', 'facebook', 'twitter', 'instagram', 'yellowpages']):
                        vulnerability_data['website_found'] = True
                        if not vulnerability_data['website_url'] and result.get('url', '').startswith('http'):
                            vulnerability_data['website_url'] = result.get('url', '')
            
            vulnerability_data['social_media'] = list(social_found)
            
            # Score vulnerabilities
            if not vulnerability_data['website_found']:
                vulnerability_data['website_issues'].append({
                    'quote': 'No professional website found in search results',
                    'source_url': 'Multi-Engine Search',
                    'source_domain': 'Analysis',
                    'found_date': datetime.now().strftime('%Y-%m-%d'),
                    'keyword_matched': 'no website'
                })
                vulnerability_data['vulnerability_score'] += 25
            
            if len(vulnerability_data['social_media']) < 2:
                vulnerability_data['marketing_gaps'].append({
                    'quote': f'Weak social media presence - only on {len(vulnerability_data["social_media"])} platform(s)',
                    'source_url': 'Multi-Engine Search',
                    'source_domain': 'Analysis',
                    'found_date': datetime.now().strftime('%Y-%m-%d'),
                    'keyword_matched': 'social presence'
                })
                vulnerability_data['vulnerability_score'] += 15
            
            if vulnerability_data['mentions'] < 10:
                vulnerability_data['seo_problems'].append({
                    'quote': f'Low online visibility - only {vulnerability_data["mentions"]} mentions found',
                    'source_url': 'Multi-Engine Search',
                    'source_domain': 'Analysis',
                    'found_date': datetime.now().strftime('%Y-%m-%d'),
                    'keyword_matched': 'online visibility'
                })
                vulnerability_data['vulnerability_score'] += 20
                
        except Exception as e:
            print(f"  Deep search error: {e}")
        
        return vulnerability_data


# Convenience functions for backward compatibility
def search_multiple_engines(query, max_results=10):
    """Search across multiple engines - main entry point"""
    return MultiEngineSearcher.search(query, max_results)


def deep_search_business(business_name, location):
    """Deep business vulnerability search - main entry point"""
    return MultiEngineSearcher.deep_business_search(business_name, location)
