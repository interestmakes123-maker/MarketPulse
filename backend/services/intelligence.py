import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor, IsolationForest, RandomForestClassifier
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error
from .market import history

def _features(df):
    x=pd.DataFrame(index=df.index)
    x["return1"]=df.close.pct_change()
    x["return5"]=df.close.pct_change(5)
    x["return10"]=df.close.pct_change(10)
    x["volatility10"]=x.return1.rolling(10).std()
    x["volume_ratio"]=df.volume/(df.volume.rolling(20).mean())
    x["sma5"]=df.close/df.close.rolling(5).mean()-1
    x["sma20"]=df.close/df.close.rolling(20).mean()-1
    x["range"]= (df.high-df.low)/df.close
    return x.replace([np.inf,-np.inf],np.nan)

def technical(symbol):
    d=history(symbol,"2y")
    c=d.close
    delta=c.diff()
    gain=delta.clip(lower=0).rolling(14).mean()
    loss=(-delta.clip(upper=0)).rolling(14).mean()
    rs=gain/loss.replace(0,np.nan)
    rsi=100-(100/(1+rs))
    ema12=c.ewm(span=12,adjust=False).mean()
    ema26=c.ewm(span=26,adjust=False).mean()
    macd=ema12-ema26
    signal=macd.ewm(span=9,adjust=False).mean()
    sma20=c.rolling(20).mean()
    std=c.rolling(20).std()
    return {"symbol":symbol.upper(),"rsi14":_num(rsi.iloc[-1]),"macd":_num(macd.iloc[-1]),
            "macd_signal":_num(signal.iloc[-1]),"sma20":_num(sma20.iloc[-1]),
            "ema12":_num(ema12.iloc[-1]),"ema26":_num(ema26.iloc[-1]),
            "bollinger_upper":_num((sma20+2*std).iloc[-1]),"bollinger_lower":_num((sma20-2*std).iloc[-1]),
            "interpretation":"Indicators describe historical price behaviour; they are not standalone trading signals."}

def _num(v):
    return None if pd.isna(v) else round(float(v),4)

def risk(symbol):
    d=history(symbol,"2y")
    r=d.close.pct_change().dropna()
    equity=(1+r).cumprod()
    drawdown=equity/equity.cummax()-1
    return {"symbol":symbol.upper(),"annualized_volatility_pct":round(float(r.std()*np.sqrt(252)*100),2),
            "max_drawdown_pct":round(float(drawdown.min()*100),2),
            "best_day_pct":round(float(r.max()*100),2),"worst_day_pct":round(float(r.min()*100),2),
            "observations":int(len(r)),"method":"Historical daily returns; past risk does not predict future risk."}

def prediction(symbol):
    d=history(symbol,"5y")
    f=_features(d)
    dataset=f.copy()
    dataset["target"]=d.close.shift(-1)/d.close-1
    dataset=dataset.dropna()
    if len(dataset)<100:
        raise ValueError("Not enough clean daily history to train a prediction model (need about 100 rows).")
    X=dataset.drop(columns="target"); y=dataset.target
    split=max(60,int(len(dataset)*.8))
    model=RandomForestRegressor(n_estimators=180,max_depth=6,min_samples_leaf=3,random_state=42,n_jobs=-1)
    model.fit(X.iloc[:split],y.iloc[:split])
    pred=model.predict(X.iloc[split:])
    mae=float(mean_absolute_error(y.iloc[split:],pred))*100
    latest=f.iloc[[-1]].fillna(0)
    model.fit(X,y)
    next_return=float(model.predict(latest)[0])
    price=float(d.close.iloc[-1])
    importance=sorted([{"feature":k,"importance":round(float(v),4)} for k,v in zip(X.columns,model.feature_importances_)],key=lambda z:z["importance"],reverse=True)
    return {"symbol":symbol.upper(),"last_close":round(price,2),"estimated_next_session_close":round(price*(1+next_return),2),
            "estimated_return_pct":round(next_return*100,2),"holdout_mae_pct_points":round(mae,3),
            "training_rows":len(dataset),"test_rows":len(dataset)-split,"top_features":importance[:5],
            "warning":"Experimental one-step statistical estimate, not a reliable forecast or investment recommendation. Model is trained on historical data and can fail under changing market conditions."}

def anomaly(symbol):
    d=history(symbol,"2y")
    f=_features(d).dropna()
    if len(f)<50: raise ValueError("Not enough history for anomaly detection.")
    model=IsolationForest(contamination=.04,random_state=42)
    labels=model.fit_predict(f)
    scores=model.decision_function(f)
    tail=[]
    for i in np.where(labels==-1)[0][-12:]:
        tail.append({"date":f.index[i].strftime("%Y-%m-%d"),"close":round(float(d.loc[f.index[i],"close"]),2),
                     "daily_return_pct":round(float(f.return1.iloc[i]*100),2),
                     "volume_ratio":_num(f.volume_ratio.iloc[i]),"anomaly_score":round(float(scores[i]),4)})
    return {"symbol":symbol.upper(),"anomaly_count":int((labels==-1).sum()),"recent_anomalies":tail,
            "method":"Isolation Forest on returns, rolling volatility, volume ratio and moving-average distance.",
            "warning":"An anomaly means unusual relative to this sample; it does not imply manipulation or predict direction."}

def regime(symbol):
    d=history(symbol,"3y")
    f=_features(d).dropna()
    if len(f)<80: raise ValueError("Not enough history for market-regime classification.")
    z=StandardScaler().fit_transform(f[["return5","volatility10","sma20"]])
    labels=KMeans(n_clusters=3,n_init=10,random_state=42).fit_predict(z)
    recent=labels[-20:]
    counts=np.bincount(recent,minlength=3)
    means=f.assign(cluster=labels).groupby("cluster")[["return5","volatility10","sma20"]].mean()
    current=int(recent[-1]); row=means.loc[current]
    if row.return5>.008 and row.sma20>0: label="Upward-trending pattern"
    elif row.return5<-.008 and row.sma20<0: label="Downward-trending pattern"
    elif row.volatility10>means.volatility10.median(): label="Higher-volatility pattern"
    else: label="Sideways / mixed pattern"
    return {"symbol":symbol.upper(),"current_cluster":current,"regime":label,
            "recent_cluster_days":int(counts[current]),"cluster_profiles":means.round(5).reset_index().to_dict("records"),
            "warning":"Unsupervised grouping of historical patterns, not a prediction of future market direction."}

def clustering(symbols):
    symbols=list(dict.fromkeys(s.upper().strip() for s in symbols if s.strip()))
    if len(symbols)<3: raise ValueError("Provide at least three valid NSE symbols for clustering.")
    rows=[]
    for s in symbols[:20]:
        d=history(s,"1y")
        r=d.close.pct_change().dropna()
        rows.append({"symbol":s,"return_pct":float((d.close.iloc[-1]/d.close.iloc[0]-1)*100),
                     "volatility_pct":float(r.std()*np.sqrt(252)*100),
                     "mean_daily_volume":float(d.volume.mean())})
    frame=pd.DataFrame(rows).set_index("symbol")
    scaled=StandardScaler().fit_transform(frame)
    labels=KMeans(n_clusters=min(3,len(frame)),n_init=10,random_state=42).fit_predict(scaled)
    return {"clusters":[{"symbol":s,"cluster":int(label),"return_pct":round(float(frame.loc[s,"return_pct"]),2),
                         "volatility_pct":round(float(frame.loc[s,"volatility_pct"]),2)} for s,label in zip(frame.index,labels)],
            "method":"K-Means over one-year total return, annualized volatility and average volume. Group labels have no ranking."}

def compare(symbols):
    symbols=list(dict.fromkeys(s.upper().strip() for s in symbols if s.strip()))
    if len(symbols)<2: raise ValueError("Enter at least two symbols.")
    result=[]
    for s in symbols[:6]:
        d=history(s,"1y"); r=d.close.pct_change().dropna()
        result.append({"symbol":s,"latest_close":round(float(d.close.iloc[-1]),2),
                       "period_return_pct":round(float((d.close.iloc[-1]/d.close.iloc[0]-1)*100),2),
                       "annualized_volatility_pct":round(float(r.std()*np.sqrt(252)*100),2),
                       "max_drawdown_pct":round(float(((1+r).cumprod()/(1+r).cumprod().cummax()-1).min()*100),2)})
    return {"comparison":result,"period":"Approximately one year","note":"Past performance is not a guarantee of future results."}
