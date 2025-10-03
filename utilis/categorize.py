DEFAULT_RULES = {
    "Travel": ["flight","hotel","airlines","uber","taxi","bus","train"],
    "Marketing": ["ads","advertising","facebook ads","google ads","campaign"],
    "Office": ["chair","desk","paper","printer","stationery","monitor"],
    "Utilities": ["electricity","internet","wifi","gas","water"],
    "Food": ["restaurant","meal","food","cafe","catering"],
}

def categorize(text, rules=DEFAULT_RULES):
    t = text.lower()
    for cat, kws in rules.items():
        if any(kw in t for kw in kws):
            return cat
    return "Other"
