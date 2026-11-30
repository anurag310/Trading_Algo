def fundamental_score(f):
    checks = {
        "ROE > 15%": (f.get("ROE"), lambda x:x > .15, 15),
        "ROCE > 15%": (f.get("ROCE (estimated)"), lambda x:x > .15, 15),
        "Debt/equity < 1": (f.get("Debt / Equity"), lambda x:x < 1, 15),
        "Revenue growth positive": (f.get("Revenue Growth"), lambda x:x > 0, 10),
        "Earnings growth positive": (f.get("Earnings Growth"), lambda x:x > 0, 10),
        "Operating cash flow positive": (f.get("Operating Cash Flow"), lambda x:x > 0, 15),
        "Free cash flow positive": (f.get("Free Cash Flow"), lambda x:x > 0, 10),
        "Profit margin positive": (f.get("Profit Margin"), lambda x:x > 0, 10)}
    available = earned = 0
    detail = {}
    for name, (value, test, weight) in checks.items():
        if value is None: detail[name] = "Unavailable"; continue
        available += weight
        passed = bool(test(value)); earned += weight if passed else 0
        detail[name] = "Pass" if passed else "Needs review"
    return (round(100*earned/available) if available else None), detail

def valuation_note(f):
    pe = f.get("Trailing P/E")
    if pe is None: return "P/E unavailable. Compare valuation with industry peers and historical ranges."
    if pe <= 0: return "Negative earnings make P/E less meaningful."
    return "No universal fair P/E exists. Compare peer valuation, growth, quality, cash flows and historical multiples."
