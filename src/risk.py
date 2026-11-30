def position_size(capital, entry, stop, risk_fraction=.01, max_position_fraction=.10):
    if capital<=0 or entry<=0 or stop<=0 or stop>=entry:
        return {"shares":0,"position_value":0.0,"cash_risk":0.0,"note":"Invalid inputs; long stop must be below entry."}
    risk_budget = capital*risk_fraction
    shares = max(0,min(int(risk_budget//(entry-stop)),int(capital*max_position_fraction//entry)))
    return {"shares":shares,"position_value":shares*entry,"cash_risk":shares*(entry-stop),
            "risk_budget":risk_budget,"note":"Illustrative only; gaps can exceed stop risk."}
