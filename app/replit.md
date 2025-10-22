# SalesHunter AI

## Overview
SalesHunter AI is a premium, AI-powered lead generation and outreach automation platform designed to help users find and secure clients quickly. Its core promise is to help users "Find your first paying client in 72 hours using AI." The platform achieves this by scraping business directories, analyzing business weaknesses using AI and Bing search intelligence to calculate a "profit score," and then generating personalized outreach campaigns. This provides users with a strategic advantage by identifying businesses with specific pain points that can be addressed.

**Key Capabilities:**
- AI-powered business prospecting from multiple sources (Yellow Pages, Yelp, Google Maps) enhanced with Bing deep search intelligence for real-world data (e.g., negative reviews, social media presence).
- Automated weakness detection, profit scoring (0-100) with classifications like 🔥 HOT PROSPECT, and urgency ratings.
- Transparent score breakdown system showing how each weakness contributes to the opportunity score with verifiable evidence.
- Personalized email and DM generation with various tones.
- Integrated Lead Manager CRM for pipeline management with drag-and-drop functionality, quick actions, and activity logging.
- ROI Calculator for demonstrating revenue potential.
- Comprehensive Help Center, training resources, and bonus materials for client acquisition.
- Modern UI/UX with AJAX navigation for a smooth, single-page application (SPA)-like experience.

## User Preferences
Preferred communication style: Simple, everyday language.
Design preference: Modern, premium dark UI with gradients, animations, and Phosphor icons to convey AI power and value.
Icons: Phosphor Icons (modern, consistent icon set)

## System Architecture

### Frontend Architecture
- **Template Engine**: Flask/Jinja2 for server-side rendering, featuring a multi-page application structure with a shared base template.
- **UI/UX**: Premium dark UI with an orange/blue gradient color scheme, card-based layouts, and Phosphor Icons. The design emphasizes a modern, professional aesthetic with responsive grid layouts and a mobile-first approach.
- **Navigation**: Categorized sidebar navigation (Core Features, Outreach Tools, Resources) and a fixed top navbar. AJAX navigation provides smooth, SPA-like transitions without full page reloads.
- **Interactivity**: Vanilla JavaScript is used for dynamic elements and AJAX interactions, without relying on heavy frontend frameworks.

### Backend Architecture
- **Web Framework**: Flask (Python).
- **Authentication**: Auto-register login system, username/password authentication with SHA-256 hashing, and Flask-Session for session management.
- **Business Logic**:
    - **`scrapers.py`**: Handles lead acquisition with verifiable evidence collection. This module performs intelligent scraping, integrating Bing search results to gather real business intelligence (e.g., negative reviews, social media presence). It detects multiple weaknesses, calculates a profit score (0-100), and assigns urgency ratings. Crucially, it provides a transparent score breakdown with evidence (quotes, URLs, verification status) for each identified weakness.
    - **`ai_generator.py`**: Manages content generation for personalized outreach messages (email, DM) with configurable tones (Friendly, Expert, Bold), using lead data for personalization.

### Database Schema
- **Technology**: SQLite (database.db).
- **Tables**:
    - `users`: Stores user credentials.
    - `searches`: Records user search queries.
    - `leads`: Stores detailed information about each prospected business, including name, rating, contact info, identified weaknesses, profit score, urgency, and source. The `score_breakdown` is stored as JSON within this table.
- **Relationships**: One-to-many relationships link users to searches and searches to leads, allowing for comprehensive history tracking.

## External Dependencies

### Third-Party Libraries
- **Backend**: Flask, Flask-Session, BeautifulSoup4 (bs4) for HTML parsing, Requests for HTTP calls.
- **Frontend**: Phosphor Icons 2.0.3 (via CDN).

### External Services (Planned/Simulated)
- **Web Scraping Targets**: Yellow Pages, Yelp, Google Maps (currently simulated to avoid rate limiting and legal concerns, but designed for real integration).

### Environment Configuration
- **Session Secret**: `SESSION_SECRET` environment variable for Flask session encryption.

### File System Dependencies
- **Database**: `database.db` (SQLite).
- **Static Assets**: `/static/css/style.css`.
- **Templates**: `/templates/*.html`.