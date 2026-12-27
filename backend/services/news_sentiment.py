import re, xml.etree.ElementTree as ET
from urllib.request import Request, urlopen
from urllib.parse import quote
from datetime import datetime, timezone

POS={"gain","gains","growth","profit","profits","surge","rises","rise","strong","beats","record","upgrade","positive","recovery","expansion","wins"}
NEG={"loss","losses","fall","falls","drop","drops","decline","weak","misses","downgrade","crisis","fraud","probe","debt","negative","cuts"}
def sentiment(text):
    words=set(re.findall(r"[a-z]+",text.lower()))
    p=len(words&POS); n=len(words&NEG)
    score=(p-n)/max(1,p+n)
    label="Positive" if score>.15 else "Negative" if score<-.15 else "Neutral"
    return {"label":label,"score":round(score,3),"positive_terms":p,"negative_terms":n}

def fetch(symbol):
    url=f"https://news.google.com/rss/search?q={quote(symbol+' NSE stock')}&hl=en-IN&gl=IN&ceid=IN:en"
    try:
        req=Request(url,headers={"User-Agent":"Mozilla/5.0"})
        data=urlopen(req,timeout=10).read()
        root=ET.fromstring(data)
        items=[]
        for item in root.findall(".//item")[:12]:
            title=item.findtext("title","")
            link=item.findtext("link","")
            desc=item.findtext("description","")
            s=sentiment(title+" "+desc)
            items.append({"title":title,"url":link,"published":item.findtext("pubDate",""),**s})
        counts={k:sum(x["label"]==k for x in items) for k in ["Positive","Neutral","Negative"]}
        overall=sum(x["score"] for x in items)/len(items) if items else 0
        return {"symbol":symbol.upper(),"articles":items,"counts":counts,"average_sentiment":round(overall,3),
                "method":"Transparent keyword baseline; not a trained language model. Headlines may be noisy or irrelevant."}
    except Exception as e:
        return {"symbol":symbol.upper(),"articles":[],"counts":{"Positive":0,"Neutral":0,"Negative":0},
                "average_sentiment":0,"warning":f"News retrieval unavailable: {str(e)[:140]}"}
