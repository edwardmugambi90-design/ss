"""
Proxy Configuration for SalesHunter Scrapers

To enable proxy rotation:
1. Sign up for a proxy service (see SCRAPING_GUIDE.md)
2. Set your credentials here
3. Set PROXY_ENABLED = True
"""

# ============= PROXY SETTINGS =============

# Set to True to enable proxies
PROXY_ENABLED = False

# Webshare Example (https://www.webshare.io/)
# Free tier: 10 rotating proxies + 1GB bandwidth
PROXY_USERNAME = ''  # Your Webshare username
PROXY_PASSWORD = ''  # Your Webshare password
PROXY_SERVER = 'proxy.webshare.io:80'

# ScraperAPI Example (https://www.scraperapi.com/)
# Free tier: 5,000 API calls/month
SCRAPERAPI_ENABLED = False
SCRAPERAPI_KEY = ''  # Your ScraperAPI key

# ============= FUNCTIONS =============

def get_proxies():
    """
    Get proxy configuration if enabled
    Returns: dict with 'http' and 'https' proxy URLs, or None if disabled
    """
    if not PROXY_ENABLED or not PROXY_USERNAME or not PROXY_PASSWORD:
        return None
    
    proxy_url = f'http://{PROXY_USERNAME}:{PROXY_PASSWORD}@{PROXY_SERVER}'
    return {
        'http': proxy_url,
        'https': proxy_url
    }

def get_scraperapi_url(target_url):
    """
    Convert a regular URL to ScraperAPI format
    
    Args:
        target_url: The URL you want to scrape
    
    Returns:
        ScraperAPI URL that handles proxies/CAPTCHAs automatically
    """
    if not SCRAPERAPI_ENABLED or not SCRAPERAPI_KEY:
        return target_url
    
    return f'http://api.scraperapi.com?api_key={SCRAPERAPI_KEY}&url={target_url}'

def test_proxy():
    """Test if proxy is working"""
    import requests
    
    proxies = get_proxies()
    
    if not proxies:
        print("❌ Proxies not configured. Set PROXY_ENABLED = True and add credentials.")
        return False
    
    try:
        print("🔄 Testing proxy connection...")
        response = requests.get('https://httpbin.org/ip', proxies=proxies, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Proxy working! Your IP appears as: {data.get('origin')}")
            return True
        else:
            print(f"❌ Proxy returned status code: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Proxy connection failed: {e}")
        print("\nTroubleshooting:")
        print("1. Check your username/password")
        print("2. Verify PROXY_SERVER address")
        print("3. Check if you have bandwidth remaining")
        return False

if __name__ == '__main__':
    # Run this file to test your proxy configuration
    print("=== SalesHunter Proxy Configuration Test ===\n")
    
    if PROXY_ENABLED:
        test_proxy()
    else:
        print("ℹ️  Proxies are currently DISABLED")
        print("\nTo enable proxies:")
        print("1. Sign up for a proxy service (see SCRAPING_GUIDE.md)")
        print("2. Set PROXY_ENABLED = True")
        print("3. Add your credentials to this file")
        print("4. Run: python proxy_config.py")
