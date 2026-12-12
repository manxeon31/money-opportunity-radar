"""No-paid-API bridge: validate research snapshot, publish dashboard, notify."""
import datetime as dt
import json
import math
import sys
from pathlib import Path
from radar import ROOT, TODAY, URL, validate, source, persist, notify, FIELDS, telegram

from cash_yields import validate_yields
from action_queue import reconcile

INCOMING=ROOT/"data/incoming.json"
ACTIVE=ROOT/"data/active.json"
STATE=ROOT/"data/delivery.json"

def load(p):
    return json.loads(p.read_text(encoding="utf-8"))

def prepare(raw, previous, today=TODAY):
    required={"date","benchmark_apy_pct","offers","coverage_gaps"}
    if not required <= set(raw) or set(raw)-required-{"cash_yields","action_queue"}:
        raise ValueError("Incorrect incoming snapshot fields")
    date=dt.date.fromisoformat(raw["date"])
    if not 0<=(today-date).days<=8:
        raise ValueError("Stale or future incoming snapshot")
    benchmark=raw["benchmark_apy_pct"]
    if isinstance(benchmark,bool) or not isinstance(benchmark,(int,float)) or not math.isfinite(benchmark) or not 0<=benchmark<=20:
        raise ValueError("Invalid benchmark")
    if not isinstance(raw["offers"],list) or len(raw["offers"])>10 or not isinstance(raw["coverage_gaps"],str):
        raise ValueError("Invalid offer list")
    # Sources are attested by the ChatGPT research task; this is format validation only.
    sources={source(x["source_url"]) for x in raw["offers"]}
    offers=validate(raw,sources,benchmark,date)
    if raw["offers"] and not offers:
        raise ValueError("All incoming offers failed validation")
    prior={(x["provider"].casefold(),x["offer"].casefold()):x for x in previous.get("offers",[])}
    for x in offers:
        old=prior.get((x["provider"].casefold(),x["offer"].casefold()))
        keys=["gross","deadline","locked_capital","hold_days","qualification","fee_waiver","eligibility"]
        x["change"]="NEW" if old is None else ("CHANGED" if any(old.get(k)!=x.get(k) for k in keys) else "UNCHANGED")
    return {"date":raw["date"],"benchmark_apy_pct":benchmark,"offers":offers,
            "cash_yields":validate_yields(raw.get("cash_yields",[]),date),
            "action_queue":reconcile(raw.get("action_queue",[]),previous.get("action_queue",[]),date),
            "coverage_gaps":raw["coverage_gaps"][:2000],
            "status":"ChatGPT scheduled web research; GitHub recalculates estimates and validates format, not source content"}

def refresh():
    if not INCOMING.exists():
        print("No incoming scan yet"); return
    raw=load(INCOMING)
    previous=load(ACTIVE) if ACTIVE.exists() else {}
    if raw["date"]<=previous.get("date",""):
        print("Snapshot already processed or older"); return
    persist(prepare(raw,previous))
    print("Updated public dashboard")

def state():
    return load(STATE) if STATE.exists() else {}

def remember(s):
    STATE.write_text(json.dumps(s,indent=2)+"\n",encoding="utf-8")

def digest(force=False):
    if not ACTIVE.exists(): return
    data=load(ACTIVE)
    s=state()
    if not force and (not INCOMING.exists() or data["date"]!=load(INCOMING)["date"] or s.get("digest")==data["date"]):
        print("No new digest to send"); return
    if not 0<=(TODAY-dt.date.fromisoformat(data["date"])).days<=8:
        print("Stale snapshot; digest skipped"); return
    notify()
    s["digest"]=data["date"]
    remember(s)

def expiry():
    if not ACTIVE.exists(): return
    s=state()
    if s.get("expiry")==str(TODAY):
        print("Already checked today"); return
    notify(True)
    s["expiry"]=str(TODAY)
    remember(s)

if __name__=="__main__":
    try:
        mode=sys.argv[1]
        if mode=="refresh": refresh()
        elif mode=="digest": digest()
        elif mode=="send-current": digest(True)
        elif mode=="expiry": expiry()
        else: raise ValueError("Unknown mode")
    except Exception as e:
        print("Free radar bridge failed: "+type(e).__name__,file=sys.stderr)
        sys.exit(1)
