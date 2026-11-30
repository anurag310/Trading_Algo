def score_signal(df, fscore, strategy):
    r = df.dropna(subset=["Close"]).iloc[-1]
    score, reasons = 0, []
    tests = [
        (r.Close > r.SMA50 if r.SMA50 == r.SMA50 else False, "Price above SMA50"),
        (r.Close > r.SMA200 if r.SMA200 == r.SMA200 else False, "Price above SMA200"),
        (r.MACD > r.MACD_Signal, "MACD bullish"),
        (40 <= r.RSI <= 65, "RSI in constructive range"),
        (r.Relative_Volume > 1.2 if r.Relative_Volume == r.Relative_Volume else False, "Volume above 20-day average")]
    for passed, reason in tests:
        if passed: score += 1; reasons.append(reason)
    if strategy == "Long-term":
        if fscore is not None and fscore >= 65: score += 2; reasons.append("Fundamental score >=65")
        elif fscore is not None and fscore < 40: score -= 2; reasons.append("Weak fundamental score")
    elif fscore is not None and fscore < 25:
        score -= 1; reasons.append("Fundamental quality caution")
    signal = "BUY WATCHLIST" if score >= 5 else "WATCH / WAIT" if score >= 3 else "AVOID / REVIEW" if score <= 0 else "NEUTRAL"
    return {"Signal": signal, "Rule Score": score, "Reasons": reasons or ["No strong confirmation."],
            "Disclaimer": "Research signal only, not a personalized investment recommendation."}
