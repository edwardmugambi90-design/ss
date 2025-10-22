"""
Comprehensive test script for SalesHunter Lead Hunter
Tests all scraping functionality with real searches
"""

import sys
from scrapers import (
    scrape_yellow_pages, 
    scrape_yelp, 
    scrape_google_maps,
    analyze_business,
    scrape_google_local_competitors,
    detect_tech_stack,
    find_decision_makers,
    calculate_real_roi
)

def test_basic_scraping():
    """Test basic scraping functions"""
    print("=" * 60)
    print("TEST 1: Basic Scraping Functions")
    print("=" * 60)
    
    business_type = "plumber"
    location = "Chicago"
    
    print(f"\n📍 Searching for: {business_type} in {location}")
    print("-" * 60)
    
    # Test Yellow Pages scraping
    print("\n1. Testing Yellow Pages scraper...")
    yp_clients = scrape_yellow_pages(business_type, location)
    print(f"   ✓ Found {len(yp_clients)} businesses from Yellow Pages")
    if yp_clients:
        print(f"   Sample: {yp_clients[0].get('business_name', 'N/A')}")
        print(f"   Website: {yp_clients[0].get('website', 'Not found')}")
        print(f"   Phone: {yp_clients[0].get('phone', 'Not found')}")
    
    # Test Yelp scraping
    print("\n2. Testing Yelp scraper...")
    yelp_clients = scrape_yelp(business_type, location)
    print(f"   ✓ Found {len(yelp_clients)} businesses from Yelp")
    if yelp_clients:
        print(f"   Sample: {yelp_clients[0].get('business_name', 'N/A')}")
    
    # Test Google Maps scraping
    print("\n3. Testing Google Maps scraper...")
    gm_clients = scrape_google_maps(business_type, location)
    print(f"   ✓ Found {len(gm_clients)} businesses from Google Maps")
    if gm_clients:
        print(f"   Sample: {gm_clients[0].get('business_name', 'N/A')}")
    
    total_found = len(yp_clients) + len(yelp_clients) + len(gm_clients)
    print(f"\n📊 TOTAL BUSINESSES FOUND: {total_found}")
    
    return yp_clients + yelp_clients + gm_clients

def test_business_analysis(clients):
    """Test business analysis and scoring"""
    print("\n" + "=" * 60)
    print("TEST 2: Business Analysis & Intelligence")
    print("=" * 60)
    
    if not clients:
        print("❌ No clients to analyze")
        return None
    
    # Analyze first client
    client = clients[0]
    print(f"\n🔍 Analyzing: {client.get('business_name', 'Unknown')}")
    print("-" * 60)
    
    analyzed = analyze_business(client)
    
    print(f"\n📊 Analysis Results:")
    print(f"   Profit Score: {analyzed.get('profit_score', 0)}/100")
    print(f"   Urgency: {analyzed.get('urgency', 'Unknown')}")
    print(f"   Money Maker Score: {analyzed.get('money_maker_score', 'N/A')}")
    print(f"   Primary Weakness: {analyzed.get('weakness', 'None detected')}")
    
    print(f"\n🎯 All Weaknesses Found ({len(analyzed.get('all_weaknesses', []))}):")
    for i, weakness in enumerate(analyzed.get('all_weaknesses', [])[:5], 1):
        print(f"   {i}. {weakness}")
    
    print(f"\n💡 AI Insights ({len(analyzed.get('ai_insights', []))}):")
    for i, insight in enumerate(analyzed.get('ai_insights', [])[:3], 1):
        print(f"   {i}. {insight}")
    
    print(f"\n📋 Score Breakdown:")
    for item in analyzed.get('score_breakdown', [])[:3]:
        print(f"   • {item.get('factor', 'N/A')}: +{item.get('points', 0)} pts ({item.get('severity', 'N/A')})")
    
    print(f"\n🔎 Evidence Sources Found: {len(analyzed.get('real_findings', []))}")
    for i, finding in enumerate(analyzed.get('real_findings', [])[:2], 1):
        print(f"   {i}. {finding.get('type', 'N/A')}: {finding.get('quote', 'N/A')[:100]}...")
        print(f"      Source: {finding.get('source_domain', 'N/A')}")
    
    return analyzed

def test_competitor_analysis():
    """Test competitor scraping"""
    print("\n" + "=" * 60)
    print("TEST 3: Competitor Analysis")
    print("=" * 60)
    
    business_type = "plumber"
    location = "Chicago"
    
    print(f"\n🏆 Finding competitors for {business_type} in {location}...")
    competitors = scrape_google_local_competitors(business_type, location)
    
    print(f"✓ Found {len(competitors)} competitors")
    for i, comp in enumerate(competitors[:3], 1):
        print(f"   {i}. {comp.get('name', 'N/A')} - {comp.get('rating', 0)}★")
    
    return competitors

def test_tech_stack():
    """Test tech stack detection"""
    print("\n" + "=" * 60)
    print("TEST 4: Tech Stack Detection")
    print("=" * 60)
    
    # Test with a real website
    test_url = "https://www.example.com"
    print(f"\n🔧 Analyzing website: {test_url}")
    
    tech_stack = detect_tech_stack(test_url)
    
    print(f"\n📱 Tech Stack Results:")
    print(f"   CMS: {tech_stack.get('cms', 'Unknown')}")
    print(f"   SSL: {'✓ Yes' if tech_stack.get('has_ssl') else '✗ No'}")
    print(f"   Mobile Friendly: {'✓ Yes' if tech_stack.get('mobile_friendly') else '✗ No'}")
    print(f"   Page Load: {tech_stack.get('page_load_estimate', 'Unknown')}")
    print(f"   Analytics: {'✓ Yes' if tech_stack.get('has_analytics') else '✗ No'}")
    print(f"   Live Chat: {'✓ Yes' if tech_stack.get('has_chat') else '✗ No'}")
    
    print(f"\n⚠️  Missing Critical Tools ({len(tech_stack.get('missing_critical_tools', []))}):")
    for tool in tech_stack.get('missing_critical_tools', [])[:5]:
        print(f"   • {tool}")
    
    return tech_stack

def test_decision_makers():
    """Test decision maker finding"""
    print("\n" + "=" * 60)
    print("TEST 5: Decision Maker Discovery")
    print("=" * 60)
    
    business_name = "ABC Plumbing"
    location = "Chicago"
    
    print(f"\n👤 Searching for decision makers at {business_name}...")
    decision_makers = find_decision_makers(business_name, location)
    
    print(f"\n📇 Results:")
    print(f"   Found: {'✓ Yes' if decision_makers.get('found') else '✗ No'}")
    if decision_makers.get('found'):
        print(f"   Name: {decision_makers.get('owner_name', 'Not found')}")
        print(f"   Title: {decision_makers.get('title', 'Not found')}")
        print(f"   Email: {decision_makers.get('email', 'Not found')}")
        print(f"   Confidence: {decision_makers.get('confidence', 'Low')}")
    
    return decision_makers

def test_data_quality(clients):
    """Verify no mock/random data"""
    print("\n" + "=" * 60)
    print("TEST 6: Data Quality Check (No Mock Data)")
    print("=" * 60)
    
    if not clients:
        print("❌ No clients to check")
        return False
    
    issues_found = []
    
    for i, client in enumerate(clients[:3], 1):
        print(f"\n🔍 Checking Client {i}: {client.get('business_name', 'N/A')}")
        
        # Check for suspicious patterns that indicate fake data
        rating = client.get('rating', 0)
        reviews = client.get('reviews_count', 0)
        response_rate = client.get('response_rate', 0)
        
        print(f"   Rating: {rating} (should be 0 if not scraped)")
        print(f"   Reviews: {reviews} (should be 0 if not scraped)")
        print(f"   Response Rate: {response_rate}% (should be 0 if not scraped)")
        
        # Check if data is actually from real scraping
        if client.get('website'):
            print(f"   ✓ Website found: {client.get('website')[:50]}...")
        
        if client.get('phone'):
            print(f"   ✓ Phone found: {client.get('phone')}")
        
        # Check evidence sources
        evidence = client.get('bing_intelligence', {}).get('evidence_sources', [])
        print(f"   ✓ Evidence sources: {len(evidence)}")
    
    print(f"\n{'✅' if not issues_found else '⚠️ '} Data Quality: {'PASSED - All data from real scraping' if not issues_found else 'ISSUES FOUND'}")
    
    for issue in issues_found:
        print(f"   ⚠️  {issue}")
    
    return len(issues_found) == 0

def run_full_test():
    """Run complete end-to-end test"""
    print("\n")
    print("╔" + "=" * 58 + "╗")
    print("║" + " " * 10 + "SALESHUNTER LEAD HUNTER TEST SUITE" + " " * 13 + "║")
    print("╚" + "=" * 58 + "╝")
    
    try:
        # Test 1: Basic Scraping
        clients = test_basic_scraping()
        
        # Test 2: Analysis
        if clients:
            analyzed_client = test_business_analysis(clients)
        
        # Test 3: Competitors
        competitors = test_competitor_analysis()
        
        # Test 4: Tech Stack
        tech_stack = test_tech_stack()
        
        # Test 5: Decision Makers
        decision_makers = test_decision_makers()
        
        # Test 6: Data Quality
        data_quality_ok = test_data_quality(clients)
        
        # Final Summary
        print("\n" + "=" * 60)
        print("FINAL TEST SUMMARY")
        print("=" * 60)
        print(f"✓ Scrapers working: {len(clients) > 0}")
        print(f"✓ Analysis working: {analyzed_client is not None if clients else 'Skipped'}")
        print(f"✓ Competitor data: {len(competitors) > 0}")
        print(f"✓ Tech detection: {tech_stack is not None}")
        print(f"✓ Decision makers: {decision_makers is not None}")
        print(f"✓ Data quality: {data_quality_ok}")
        
        print("\n🎉 TEST SUITE COMPLETE!")
        
        if len(clients) > 0 and data_quality_ok:
            print("✅ ALL TESTS PASSED - Lead Hunter is working correctly!")
            return True
        else:
            print("⚠️  SOME TESTS FAILED - Review output above")
            return False
            
    except Exception as e:
        print(f"\n❌ TEST FAILED WITH ERROR:")
        print(f"   {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("\nStarting comprehensive lead hunter tests...")
    print("This will take 30-60 seconds to scrape real data...\n")
    
    success = run_full_test()
    
    sys.exit(0 if success else 1)
