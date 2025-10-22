"""
DuckDuckGo Scraper - Easier alternative to Google/Bing
DuckDuckGo is MUCH easier to scrape than Google:
- No aggressive bot detection
- No CAPTCHAs
- Cleaner HTML structure
- More forgiving rate limits
"""

import requests
from bs4 import BeautifulSoup
import random
import time
from urllib.parse import quote_plus
from datetime import datetime

def get_random_headers():
    """Generate realistic headers for DuckDuckGo"""
    USER_AGENTS = [
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:133.0) Gecko/20100101 Firefox/133.0',
        'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
    ]
    return {
        'User-Agent': random.choice(USER_AGENTS),
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.9',
        'Accept-Encoding': 'gzip, deflate, br',
        'DNT': '1',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1'
    }

def search_duckduckgo(query, max_results=10):
    """
    Search DuckDuckGo - Much more friendly to scraping than Google
    Returns search results with title, url, and snippet
    """
    results = []
    try:
        time.sleep(random.uniform(1, 2))
        
        search_url = f"https://html.duckduckgo.com/html/?q={quote_plus(query)}"
        
        headers = get_random_headers()
        response = requests.get(search_url, headers=headers, timeout=10)
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            
            search_results = soup.find_all('div', class_='result')
            
            for result in search_results[:max_results]:
                try:
                    title_elem = result.find('a', class_='result__a')
                    snippet_elem = result.find('a', class_='result__snippet')
                    
                    if title_elem:
                        title = title_elem.get_text(strip=True)
                        url = title_elem.get('href', '')
                        
                        if url.startswith('//duckduckgo.com/l/?uddg='):
                            url_param = url.split('uddg=')[1].split('&')[0] if 'uddg=' in url else ''
                            from urllib.parse import unquote
                            url = unquote(url_param) if url_param else url
                        
                        snippet = snippet_elem.get_text(strip=True) if snippet_elem else ''
                        
                        results.append({
                            'title': title,
                            'url': url,
                            'snippet': snippet,
                            'source': 'DuckDuckGo'
                        })
                except Exception as e:
                    continue
                    
    except Exception as e:
        print(f"DuckDuckGo search error: {e}")
    
    return results

def deep_search_duckduckgo(business_name, location):
    """
    Deep vulnerability search using DuckDuckGo
    Much easier to scrape than Google/Bing - no bot detection!
    """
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
    
    print(f"  🦆 DuckDuckGo deep search: {business_name} in {location}")
    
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
        for query_text, category in search_queries:
            try:
                time.sleep(random.uniform(2, 4))
                
                results = search_duckduckgo(query_text, max_results=15)
                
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
                                    'source_domain': 'DuckDuckGo Result',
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
                            
            except Exception as e:
                print(f"DuckDuckGo query error for {category}: {e}")
        
        time.sleep(random.uniform(2, 3))
        general_results = search_duckduckgo(f'"{business_name}" {location}', max_results=20)
        
        all_text = ' '.join([r.get('snippet', '') + ' ' + r.get('title', '') for r in general_results])
        vulnerability_data['mentions'] = all_text.lower().count(business_name.lower())
        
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
            
            if business_name.lower().replace(' ', '') in url:
                if not any(x in url for x in ['yelp', 'facebook', 'twitter', 'instagram', 'yellowpages']):
                    vulnerability_data['website_found'] = True
                    if not vulnerability_data['website_url'] and result.get('url', '').startswith('http'):
                        vulnerability_data['website_url'] = result.get('url', '')
        
        vulnerability_data['social_media'] = list(social_found)
        
        if not vulnerability_data['website_found']:
            vulnerability_data['website_issues'].append({
                'quote': 'No professional website found in search results',
                'source_url': 'DuckDuckGo Search',
                'source_domain': 'DuckDuckGo',
                'found_date': datetime.now().strftime('%Y-%m-%d'),
                'keyword_matched': 'no website'
            })
            vulnerability_data['vulnerability_score'] += 25
        
        if len(vulnerability_data['social_media']) < 2:
            vulnerability_data['marketing_gaps'].append({
                'quote': f'Weak social media presence - only on {len(vulnerability_data["social_media"])} platform(s)',
                'source_url': 'DuckDuckGo Search',
                'source_domain': 'DuckDuckGo Analysis',
                'found_date': datetime.now().strftime('%Y-%m-%d'),
                'keyword_matched': 'social presence'
            })
            vulnerability_data['vulnerability_score'] += 15
        
        if vulnerability_data['mentions'] < 10:
            vulnerability_data['seo_problems'].append({
                'quote': f'Low online visibility - only {vulnerability_data["mentions"]} mentions found',
                'source_url': 'DuckDuckGo Search',
                'source_domain': 'DuckDuckGo Analysis',
                'found_date': datetime.now().strftime('%Y-%m-%d'),
                'keyword_matched': 'online visibility'
            })
            vulnerability_data['vulnerability_score'] += 20
            
    except Exception as e:
        print(f"DuckDuckGo deep search error: {e}")
    
    return vulnerability_data
