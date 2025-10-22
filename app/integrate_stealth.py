# Quick integration patch - add this to app.py imports
import sys
sys.path.insert(0, '/home/runner/workspace')
from super_scraper import scrape_duckduckgo_stealth

# Replace the scraping calls
def scrape_all_sources(business_type, location):
    """Use ultra-stealthy scraper"""
    return scrape_duckduckgo_stealth(business_type, location)
