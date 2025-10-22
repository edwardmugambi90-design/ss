# SalesHunter AI

## Overview

SalesHunter AI is a comprehensive, AI-powered client acquisition platform designed to help entrepreneurs, freelancers, and agency owners find and secure local business clients within 72 hours. The system automates the entire sales process—from prospecting and lead intelligence gathering to personalized outreach generation and pipeline management.

**Core Value Proposition:** Transform weeks of manual prospecting into minutes of AI-powered lead hunting, with automated analysis of business weaknesses, profit scoring, and personalized pitch generation.

**Key Capabilities:**
- Multi-source lead scraping (Yellow Pages, Yelp, Google Maps, DuckDuckGo, Bing)
- AI-powered business weakness detection with verifiable evidence
- Automated profit scoring (0-100) and urgency classification
- Transparent scoring system with evidence-based breakdowns
- AI-generated personalized outreach messages (email, DM, multiple tones)
- Full-featured CRM with kanban pipeline management
- ROI calculator showing real revenue opportunities from discovered leads
- Email sequence automation for follow-ups
- PDF intelligence report generation

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture

**Technology Stack:**
- **Template Engine:** Flask/Jinja2 for server-side rendering
- **UI Framework:** Custom CSS with no heavy JavaScript frameworks
- **Design System:** Premium dark theme with orange/blue gradients, card-based layouts, and modern glassmorphism effects
- **Icons:** Phosphor Icons 2.0.3 (modern, consistent icon library)
- **Navigation Pattern:** AJAX-based single-page application (SPA) experience with `navigateTo()` JavaScript function for smooth transitions without full page reloads

**Key Design Decisions:**
- Dark UI optimized for extended use sessions with minimal eye strain
- Gradient-heavy design to convey premium AI-powered value
- Card-based information architecture for scannable content
- Mobile-first responsive grid system
- Visual hierarchy using color-coded urgency badges and profit scores

### Backend Architecture

**Web Framework:** Flask (Python) with filesystem-based session management (Flask-Session)

**Authentication System:**
- Auto-register login pattern (creates account on first login attempt)
- SHA-256 password hashing
- Session-based authentication with server-side storage

**Core Business Logic Modules:**

1. **`advanced_scrapers.py` - Multi-Engine Web Scraping System (NEW - October 2025)**
   - **Problem Addressed:** Single-source scrapers kept getting detected and blocked, causing lead hunter to fail
   - **Solution:** Intelligent multi-engine approach with automatic fallback and maximum anti-detection:
     - **Search Engines:** DuckDuckGo (primary), Brave Search (privacy-focused), Yandex (different blocking patterns)
     - **Intelligent Fallback:** If one engine fails, automatically tries next until results found
     - **Advanced Anti-Detection:**
       - Cloudscraper integration for all engines (bypasses Cloudflare, DataDome)
       - Residential-quality browser fingerprinting with perfect header matching
       - Smart delay patterns (3-6 seconds) with random "think time" injections
       - Fresh scraper instances per request to avoid fingerprinting
       - Chrome browser emulation with proper sec-ch-ua headers
       - Response validation (minimum byte checks to detect block pages)
     - **Enhanced Filtering:** Filters out blog posts, magazines, lists, rankings, and non-business results
   - **Key Classes:**
     - `MultiEngineSearcher` - Orchestrates search across all engines with fallback
     - `BraveSearchScraper`, `YandexScraper`, `DuckDuckGoScraper` - Individual engine implementations
     - `AntiDetectionHeaders` - Generates ultra-realistic browser fingerprints
     - `SmartDelay` - Human-like timing with exponential backoff
   
2. **`scrapers.py` - Legacy Scraping Engine (Enhanced to use advanced_scrapers.py)**
   - **Problem Addressed:** Need to gather real business data from multiple sources without detection
   - **Solution:** Now delegates to `advanced_scrapers.py` for maximum reliability
   - **Key Functions:**
     - `scrape_yellow_pages()`, `scrape_yelp()`, `scrape_google_maps()` - Now use multi-engine search
     - `scrape_bing_business_data()` - Updated to use `deep_search_business()` from advanced_scrapers
     - `analyze_business()` - Weakness detection and profit scoring algorithm
     - `calculate_real_roi()` - Revenue opportunity estimation based on identified weaknesses

3. **`ai_generator.py` - Content Generation Engine**
   - **Problem Addressed:** Users struggle to write personalized, effective outreach messages at scale
   - **Solution:** Template-based generation with deep personalization using discovered lead intelligence
   - **Features:**
     - Three tone options (Friendly, Expert, Bold) for different communication styles
     - Two message types (Email, Direct Message) with format-appropriate templates
     - Dynamic variable substitution using business name, weakness, profit score
     - PDF report generation using ReportLab for professional intelligence documents

4. **Anti-Detection Scraping Strategy Evolution (October 2025 Update):**
   - **Phase 1:** Basic scraping with static headers (`scrapers_backup.py`)
   - **Phase 2:** Rotating user agents and realistic headers (`SCRAPING_GUIDE.md`)
   - **Phase 3:** DuckDuckGo integration as easier alternative (`duckduckgo_scraper.py`)
   - **Phase 4:** Advanced cloudscraper integration (`super_scraper.py`)
   - **Phase 5 (CURRENT):** Multi-engine system with intelligent fallback (`advanced_scrapers.py`)
     - **Why:** Single-engine scrapers kept breaking when detected - multi-engine approach is more resilient
     - **Key Innovation:** Each engine uses cloudscraper + perfect fingerprinting + longer delays (3-6s)
     - **Result Detection:** Validates response size (DuckDuckGo >15KB) to detect block pages
     - **Cooldown System:** If blocked, adds 10-15s cooldown before trying next engine
   - **Design Rationale:** 
     - DuckDuckGo = Most reliable, least aggressive blocking
     - Brave = Privacy-focused, moderate blocking
     - Yandex = Different blocking patterns (Russian engine)
   - **Proxy Support:** Infrastructure ready (`proxy_config.py`) but disabled by default to reduce costs
   
5. **Content Filtering (October 2025):**
   - **Problem:** Lead hunter was returning blog posts, magazine articles, and "Top 10" lists instead of real businesses
   - **Solution:** Enhanced keyword and regex-based filtering
   - **Filters Applied:**
     - Publications: magazine, newspaper, blog, article, tribune, times, journal
     - List content: "2024 Top", "Best 10", "Top rated", rankings, awards
     - Directories: Yelp, Yellow Pages, Thumbtack, Angi, HomeAdvisor
     - How-to guides and complete guides
   - **Result:** Only actual business names pass through to lead database

### Database Schema

**Technology:** SQLite (database.db)

**Core Tables:**

1. **`users`**
   - Stores authentication credentials and account metadata
   - Fields: id, username, email, password (hashed), created_at

2. **`searches`**
   - Tracks all lead hunting sessions
   - Fields: id, user_id, business_type, location, created_at
   - Relationship: One user → Many searches

3. **`clients` (Central Data Model)**
   - Stores comprehensive lead intelligence
   - Core Fields: id, search_id, business_name, rating, website, phone, email, address
   - Intelligence Fields: weakness, profit_score, urgency, source
   - Advanced Fields:
     - `roi_intelligence` (JSON): Revenue opportunity analysis
     - `tech_stack` (JSON): Detected technology stack
     - `decision_maker` (JSON): Contact information for key decision-makers
     - `score_breakdown` (JSON): Transparent scoring with evidence for each weakness
     - `real_findings` (JSON): Verifiable evidence with quotes and sources
     - `pipeline_stage`: CRM pipeline position (New Lead, Contacted, Proposal Sent, Negotiating, Won, Lost)
     - `last_contact_date`: For follow-up tracking
   - Relationship: One search → Many clients

4. **`activities`**
   - Activity log for CRM interactions
   - Fields: id, client_id, activity_type, notes, created_at
   - Types: Call, Email, Meeting, Note, Intelligence Gathered

5. **`email_sequences`**
   - Automated follow-up campaign definitions
   - Fields: id, user_id, name, description, created_at

6. **`sequence_emails`**
   - Individual emails within sequences
   - Fields: id, sequence_id, day_number, subject, body, created_at

**Data Flow Design Decision:**
- All features share the same `clients` table as single source of truth
- ROI Calculator pulls aggregate statistics from actual discovered leads rather than manual input
- Score transparency through JSON-stored evidence prevents "black box" AI scoring

### Key Architectural Patterns

1. **Evidence-Based Intelligence Gathering**
   - **Problem:** Generic scraping produces unreliable, unverifiable data
   - **Solution:** Multi-phase scraping with evidence extraction:
     - Phase 1: Basic scraping for contact info and ratings
     - Phase 2: Bing deep search for real-world intelligence (reviews, social media, website issues)
     - Phase 3: Evidence extraction with regex patterns to capture actual quotes
   - **Result:** `real_findings` JSON field stores verifiable evidence with source attribution

2. **Transparent Scoring Algorithm**
   - **Problem:** Users don't trust opaque AI scoring
   - **Solution:** Breakdown-based scoring system stored in `score_breakdown` JSON
   - **Components:**
     - Website issues (0-25 points)
     - Poor rating impact (0-20 points)
     - Low review count (0-15 points)
     - Poor response rate (0-15 points)
     - Negative review evidence (0-25 points)
   - **Display:** Each score component shown with specific evidence in UI

3. **Integrated Data Flow (ROI Calculator Enhancement)**
   - **Problem:** Value calculator was disconnected from lead data, requiring manual input
   - **Solution:** `get_all_client_data_with_roi()` function aggregates actual lead intelligence
   - **Metrics Calculated:**
     - Total monthly opportunity: Sum of estimated revenue loss across all leads
     - Annual opportunity: Monthly × 12
     - High-value lead count: Leads with profit_score ≥ 70
     - Average opportunity per lead
   - **Benefit:** Demonstrates real value of AI prospecting with actual data

## External Dependencies

### Third-Party Python Libraries
- **Flask** - Web framework
- **Flask-Session** - Server-side session management
- **BeautifulSoup4** - HTML parsing for web scraping
- **Requests** - HTTP client for scraping
- **ReportLab** - PDF generation for intelligence reports
- **fake-useragent** (optional) - Realistic user agent generation for anti-detection
- **cloudscraper** (optional) - Cloudflare bypass and advanced anti-bot protection

### External Services & APIs
- **Yellow Pages** - Lead source (scraped)
- **Yelp** - Lead source (scraped)
- **Google Maps** - Lead source (scraped)
- **DuckDuckGo** - Primary search engine for intelligence gathering (preferred due to less aggressive bot detection)
- **Bing** - Deep search intelligence gathering with evidence extraction
- **Proxy Services** (infrastructure ready, not active):
  - Webshare support configured
  - ScraperAPI support configured

### Frontend Dependencies
- **Phosphor Icons 2.0.3** - Icon library (CDN-hosted)
- **Google Fonts (Inter)** - Typography

### Development Notes
- No mock data used in production (confirmed in `NO_MOCK_DATA_CONFIRMATION.md`)
- Scraping timeout increased to 300s via Gunicorn configuration to prevent worker kills
- Deep search initially caused 24-56s delays per business, later optimized
- Multiple scraper iterations visible in codebase showing anti-detection evolution