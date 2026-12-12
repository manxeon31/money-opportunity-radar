"""Cash yield tracking: separate from one-off promotional rewards."""
import datetime as dt
import math
from urllib.parse import urlsplit

TYPES={"HYSA":"APY","CD":"APY","T-bill":"investment rate","money market fund":"7-day yield"}
FIELDS={"provider","product","category","rate_pct","rate_type","as_of","term","minimum","liquidity","protection","conditions","tax","source_url","apply_url"}

def validate_yields(rows,today):
    if not isinstance(rows,list) or len(rows)>14: raise ValueError("Invalid cash yield list")
    out=[]; seen=set()
    for x in rows:
        if not isinstance(x,dict) or set(x)!=FIELDS: raise ValueError("Invalid cash yield fields")
        if any(not isinstance(x[k],str) or not x[k].strip() or len(x[k])>500 for k in FIELDS-{"rate_pct"}): raise ValueError("Invalid cash yield text")
        r=x["rate_pct"]
        if isinstance(r,bool) or not isinstance(r,(int,float)) or not math.isfinite(r) or not 0<=r<=20: raise ValueError("Invalid yield")
        if TYPES.get(x["category"])!=x["rate_type"]: raise ValueError("Invalid rate basis")
        age=(today-dt.date.fromisoformat(x["as_of"])).days
        if age<0: raise ValueError("Future yield date")
        if age>(35 if x["category"]=="T-bill" else 8): continue
        for k in ("source_url","apply_url"):
            u=urlsplit(x[k])
            if u.scheme!="https" or not u.hostname or u.username or u.password or any(c.isspace() for c in x[k]): raise ValueError("Invalid yield URL")
        ident=(x["category"],x["provider"].casefold(),x["product"].casefold())
        if ident in seen: continue
        seen.add(ident);out.append(x)
    return sorted(out,key=lambda x:(list(TYPES).index(x["category"]),-x["rate_pct"]))

def yield_messages(data,today):
    rows=validate_yields(data.get("cash_yields",[]),today)
    if not rows: return []
    header="Cash Yield Radar | Low-risk alternatives\nSnapshot: "+data["date"]
    footer="Annualized quoted rates, not identical measures. Savings/fund yields can change; T-bill auction rates are historical, not guaranteed next-auction rates. No personal recommendation."
    messages=[]; current=header
    for x in rows:
        block=(f"{x['provider']} {x['product']} | {x['rate_pct']:.3f}% {x['rate_type']}\n"
               f"Rate as of: {x['as_of']} | Term: {x['term']}\n"
               f"Minimum: {x['minimum']} | Access: {x['liquidity']}\n"
               f"Protection: {x['protection']}\nConditions: {x['conditions']}\n"
               f"Tax: {x['tax']}\nRate source: {x['source_url']}\nApply / details: {x['apply_url']}")
        if len(current+"\n\n"+block+"\n\n"+footer)>3700:
            if current!=header: messages.append(current+"\n\n"+footer)
            current=header+"\n\n"+block
        else: current+="\n\n"+block
    messages.append(current+"\n\n"+footer)
    return messages
