import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, precision_score, recall_score, roc_auc_score

FEATURES = ["RSI","MACD","MACD_Signal","MACD_Hist","ATR_Pct","Relative_Volume",
            "Return_1D","Return_5D","Return_20D","Volatility_20D","Close","SMA20","SMA50","SMA200"]

def train_and_predict(df, horizon=5, min_rows=300):
    d = df.copy()
    future = d.Close.shift(-horizon)/d.Close - 1
    d["Target"] = (future > 0).astype(float)
    d.loc[future.isna(), "Target"] = np.nan
    d = d.replace([np.inf,-np.inf],np.nan).dropna(subset=["Target"])
    if len(d) < min_rows: return {"status":"insufficient_data","message":f"Need {min_rows} labelled rows; found {len(d)}."}
    X, y = d[FEATURES], d.Target.astype(int)
    split = int(len(d)*.8)
    if split < 100 or len(d)-split < 30: return {"status":"insufficient_data","message":"Not enough rows for chronological holdout."}
    model = Pipeline([("imputer",SimpleImputer(strategy="median")),
        ("rf",RandomForestClassifier(n_estimators=300,max_depth=6,min_samples_leaf=8,
                                     class_weight="balanced_subsample",random_state=42,n_jobs=-1))])
    model.fit(X.iloc[:split],y.iloc[:split])
    pred = model.predict(X.iloc[split:])
    prob = model.predict_proba(X.iloc[split:])[:,1]
    metrics = {"Accuracy":float(accuracy_score(y.iloc[split:],pred)),
               "Precision":float(precision_score(y.iloc[split:],pred,zero_division=0)),
               "Recall":float(recall_score(y.iloc[split:],pred,zero_division=0)),
               "ROC AUC":float(roc_auc_score(y.iloc[split:],prob)) if y.iloc[split:].nunique()>1 else None,
               "Train observations":split,"Test observations":len(y)-split}
    latest = df[FEATURES].replace([np.inf,-np.inf],np.nan).tail(1)
    return {"status":"ok","metrics":metrics,"probability_up":float(model.predict_proba(latest)[0,1]),
            "note":"Uncalibrated model score, not a guaranteed chance of profit. Validate with walk-forward tests and paper trading."}
