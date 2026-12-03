"""App-wide constants and secret lookup."""
import os

import streamlit as st
from dotenv import load_dotenv

load_dotenv()

APP_NAME = "Primer"
DB_PATH = os.getenv("PAR_DB_PATH") or os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "par.db"
)

CLAUDE_MODEL = "claude-opus-5-5"
GUARDIAN_URL = "https://content.guardianapis.com/search"
GUARDIAN_SECTIONS = "business|money"
FEED_TTL_MINUTES = 30
MAX_TOPICS = 3

# Topic -> Guardian search query (searched within the business/money sections).
TOPICS = {
    "Deals & M&A": "merger OR acquisition OR takeover OR buyout",
    "IPOs & Capital Raising": 'IPO OR flotation OR "share sale" OR "bond sale" OR "stock market listing" OR fundraising',
    "Private Equity": '"private equity" OR "leveraged buyout" OR buyout OR "venture capital"',
    "Markets": '"stock market" OR stocks OR shares OR "Wall Street" OR FTSE',
    "Fed & Rates": '"Federal Reserve" OR "interest rates" OR "Bank of England" OR "central bank" OR bonds',
    "Earnings": "earnings OR profits OR results OR guidance OR revenue",
    "Tech & AI": '"artificial intelligence" OR AI OR Nvidia OR "tech stocks"',
}

# Recruiting tracks and the concept groups that come up most in their interviews.
TRACKS = {
    "Investment Banking": ["Accounting", "Valuation", "Capital Raising", "M&A & LBOs"],
    "Sales & Trading": ["Markets & Macro", "Valuation"],
    "Private Equity / VC": ["M&A & LBOs", "Valuation", "Accounting"],
    "Equity Research": ["Valuation", "Accounting", "Markets & Macro"],
    "Asset Management": ["Valuation", "Markets & Macro"],
    "Corporate Finance": ["Capital Raising", "Accounting", "Valuation"],
}

# The interview curriculum. Fixed vocabulary so concepts recur across articles.
CONCEPT_GROUPS = {
    "Accounting": [
        "Three financial statements",
        "Revenue & margins",
        "Cash flow & working capital",
        "Capex and D&A",
    ],
    "Valuation": [
        "Enterprise vs equity value",
        "Multiples & comps",
        "DCF valuation",
        "Earnings expectations",
    ],
    "Capital Raising": [
        "Debt vs equity financing",
        "IPOs & equity offerings",
        "Bonds & leveraged loans",
        "Venture & private funding",
        "Buybacks & dividends",
    ],
    "M&A & LBOs": [
        "M&A deal mechanics",
        "Synergies & accretion/dilution",
        "Leveraged buyouts",
        "Antitrust & deal risk",
    ],
    "Markets & Macro": [
        "Interest rates & the Fed",
        "Bond prices & yields",
        "Inflation",
        "Credit ratings & spreads",
        "FX & commodities",
    ],
}
CONCEPTS = [c for group in CONCEPT_GROUPS.values() for c in group]
CONCEPT_GROUP = {c: g for g, group in CONCEPT_GROUPS.items() for c in group}

MASTERY_PER_CORRECT = 10
MASTERY_LEVELS = [(0, "New"), (30, "Learning"), (60, "Solid"), (90, "Interview-ready")]

XP_PER_CORRECT = 10
XP_PER_ARTICLE = 25
CAREER_LEVELS = [(0, "Intern"), (100, "Analyst"), (250, "Associate"), (500, "VP"), (1000, "MD")]


def get_secret(name):
    """st.secrets (Streamlit Cloud) first, then environment / .env."""
    try:
        if name in st.secrets:
            return st.secrets[name] or None
    except Exception:
        pass  # no secrets.toml present
    return os.getenv(name) or None


def _level(levels, score):
    label = levels[0][1]
    for threshold, name in levels:
        if score >= threshold:
            label = name
    return label


def mastery_level(score):
    return _level(MASTERY_LEVELS, score)


def career_level(xp):
    """Returns (title, xp at which the next title unlocks or None at the top)."""
    title = _level(CAREER_LEVELS, xp)
    nxt = next((t for t, _ in CAREER_LEVELS if t > xp), None)
    return title, nxt
