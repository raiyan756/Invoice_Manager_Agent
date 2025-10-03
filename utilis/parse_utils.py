import re
from datetime import datetime

DATE_PATTERNS = [
    r"\b(\d{4}[-/]\d{1,2}[-/]\d{1,2})\b",
    r"\b(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})\b",
    r"\b([A-Za-z]{3,9}\s+\d{1,2},\s*\d{4})\b",
]

AMOUNT_PATTERNS = [
    r"(?i)(?:total|amount due|grand total)\s*[:\-]?\s*([৳$€£]?\s?\d[\d,]*(?:\.\d{2})?)",
    r"\b([৳$€£]\s?\d[\d,]*(?:\.\d{2})?)\b",
]

def _first_match(text, patterns):
    for pat in patterns:
        m = re.search(pat, text)
        if m: return m.group(1).strip()
    return None

def _normalize_amount(s):
    """Return (currency, amount) even if s is None."""
    if not s:
        return None, None  # ✅ return a tuple

    s = s.replace(",", "").replace(" ", "")
    currency = None
    for c in ["৳", "$", "€", "£"]:
        if c in s:
            currency = c
            s = s.replace(c, "")

    try:
        return currency, float(s)
    except:
        return currency, None


def guess_vendor(text):
    # heuristic: first non-empty uppercase-ish line not containing 'invoice'
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    for l in lines[:10]:
        if "invoice" not in l.lower() and len(l) <= 40:
            # often the header/vendor sits here
            return l
    return None

def extract_fields(text):
    date = _first_match(text, DATE_PATTERNS)
    amt = _first_match(text, AMOUNT_PATTERNS)
    cur, amount = _normalize_amount(amt)
    vendor = guess_vendor(text)
    return {
        "vendor": vendor,
        "date": date,
        "amount": amount,
        "currency": cur
    }

