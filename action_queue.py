"""Public research/action queue. Personal execution is tracked privately."""
import datetime as dt
import re
from urllib.parse import urlsplit

MODULES=("financial promotions","cash yields","expenses","rebates","money recovery","reward stacking","benefits")
STATES=("ready","investigate","monitor","closed")
FIELDS={"id","module","title","priority","status","value","effort","risk","evidence","action","investigate","next_check","deadline","as_of","source_url"}

def validate_actions(rows,today):
    if not isinstance(rows,list) or len(rows)>18:
        raise ValueError("Invalid action queue")
    result=[]; seen=set()
    for x in rows:
        if not isinstance(x,dict) or set(x)!=FIELDS: raise ValueError("Invalid action fields")
        if any(not isinstance(x[k],str) or not x[k].strip() or len(x[k])>500 or "\n" in x[k] or "\r" in x[k] for k in FIELDS-{"deadline"}):
            raise ValueError("Invalid action text")
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]{2,79}",x["id"]) or x["id"] in seen:
            raise ValueError("Invalid or duplicate action ID")
        seen.add(x["id"])
        if x["module"] not in MODULES or x["status"] not in STATES or x["priority"] not in ("P0","P1","P2"): raise ValueError("Invalid action classification")
        asof=dt.date.fromisoformat(x["as_of"])
        check=dt.date.fromisoformat(x["next_check"])
        if asof>today or check<asof: raise ValueError("Invalid action dates")
        if x["deadline"] is not None:
            due=dt.date.fromisoformat(x["deadline"])
            if due<today and x["status"]=="ready": raise ValueError("Expired ready action")
        u=urlsplit(x["source_url"])
        if u.scheme!="https" or not u.hostname or u.username or u.password or any(c.isspace() for c in x["source_url"]): raise ValueError("Invalid action source")
        if x["status"]=="ready" and (today-asof).days>8: raise ValueError("Stale ready action")
        result.append(x.copy())
    return sorted(result,key=lambda x:(x["priority"],x["next_check"],x["id"]))

def reconcile(rows,previous,today):
    """Retain previously open items omitted from the scan, downgrade to unverified."""
    current=validate_actions(rows,today)
    prior={x["id"]:x for x in previous}
    for x in current:
        old=prior.pop(x["id"],None)
        x["first_seen"]=old.get("first_seen",old["as_of"]) if old else x["as_of"]
        x["change"]="NEW" if old is None else ("UPDATED" if any(x[k]!=old.get(k) for k in ("status","value","deadline","action","investigate","priority")) else "UNCHANGED")
    for old in prior.values():
        if old["status"]=="closed": continue
        x=old.copy()
        x["status"]="investigate"
        x["evidence"]="Not refreshed in this scan; previous information is unverified."
        x["action"]="Recheck official source before taking action."
        x["next_check"]=str(today)
        x["change"]="NEEDS RECHECK"
        current.append(x)
    return sorted(current,key=lambda x:(x["status"]=="closed",x["priority"],x["next_check"],x["id"]))

def action_messages(data,today):
    rows=[x for x in data.get("action_queue",[]) if x["status"]!="closed"]
    if not rows: return []
    header="Weekly Action Brief | "+data["date"]
    footer="Research priorities only. Confirm eligibility and terms; track actual outcomes privately."
    messages=[]; current=header
    # Keep Telegram actionable; full queue is archived in the weekly dashboard.
    for x in rows[:8]:
        state=x["status"].upper()
        if state=="READY" and ((today-dt.date.fromisoformat(x["as_of"])).days>8 or (x["deadline"] and x["deadline"]<str(today))):
            state="RECHECK"
        block=(f"{x['priority']} | {state} | {x['title']}\n"
               f"Potential: {x['value']} | Effort: {x['effort']}\n"
               f"Action: {x['action'] if state!='RECHECK' else 'Reverify current terms first.'}\n"
               f"Investigate: {x['investigate']}\n"
               f"Risk: {x['risk']}\n"
               f"Next review: {x['next_check']} | Deadline: {x['deadline'] or 'None confirmed'}\n"
               f"Official details: {x['source_url']}")
        if len(current+"\n\n"+block+"\n\n"+footer)>3700:
            if current!=header: messages.append(current+"\n\n"+footer)
            current=header+"\n\n"+block
        else: current+="\n\n"+block
    messages.append(current+"\n\n"+footer)
    return messages
