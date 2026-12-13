"""Deterministic defensive event processing; synthetic data only."""
import hashlib
import json
import re
import sqlite3
import uuid
from datetime import datetime, timezone, timedelta
from contextlib import contextmanager

RULE_VERSION = "1.6"
RULES = {
    ("TradeShield", "identity.anomaly"): "high",
    ("TradeShield", "identity.authorization_denied"): "high",
    ("TradeShield", "identity.credential_rejected"): "medium",
    ("ModelFortress", "release.denied"): "high",
    ("MarketSentinel", "surveillance.anomaly"): "medium",
    ("MarketSentinel", "surveillance.integrity"): "high",
    ("MarketSentinel", "surveillance.model_unavailable"): "high",
    ("Infrastructure", "feed.interrupted"): "high",
    ("Infrastructure", "behavior.anomaly"): "high",
}
SOURCES = {s for s, _ in RULES}
FIELDS = {"event_id", "source", "event_type", "event_time", "entity_id", "asset_id", "synthetic"}
ID = re.compile(r"[A-Za-z0-9_.:-]{1,128}")
TRANSITIONS = {
    ("open", "investigate"): ("analyst", "investigating"),
    ("investigating", "request"): ("analyst", "awaiting_approval"),
    ("awaiting_approval", "approve"): ("approver", "contained"),
    ("awaiting_approval", "reject"): ("approver", "investigating"),
    ("contained", "recover"): ("analyst", "recovered"),
    ("recovered", "resolve"): ("analyst", "resolved"),
}

def utcnow():
    return datetime.now(timezone.utc).isoformat()

def canonical(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":"), ensure_ascii=True)

def digest(x):
    return hashlib.sha256(x.encode("utf-8")).hexdigest()

def validate(event, source):
    if not isinstance(event, dict) or set(event) != FIELDS:
        raise ValueError("Invalid event schema")
    if event["source"] != source or source not in SOURCES or event["synthetic"] is not True:
        raise ValueError("Only authorized synthetic events are allowed")
    for key in FIELDS - {"synthetic", "event_time"}:
        if not isinstance(event[key], str) or not ID.fullmatch(event[key]):
            raise ValueError("Invalid identifier: " + key)
    if not isinstance(event["event_time"], str) or len(event["event_time"]) > 64:
        raise ValueError("Invalid timestamp")
    try:
        t = datetime.fromisoformat(event["event_time"].replace("Z", "+00:00"))
        if t.utcoffset() != timezone.utc.utcoffset(t):
            raise ValueError()
        event = dict(event, event_time=t.isoformat())
    except (ValueError, TypeError, OverflowError):
        raise ValueError("Timestamp must be ISO-8601 UTC")
    return event, t.timestamp()

class Store:
    def __init__(self, path):
        self.path = path
        with self.connect() as db:
            db.executescript("""
            CREATE TABLE IF NOT EXISTS events(id TEXT PRIMARY KEY, source TEXT NOT NULL, kind TEXT NOT NULL, entity TEXT NOT NULL, epoch REAL NOT NULL, body TEXT NOT NULL, digest TEXT NOT NULL, observed TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS alerts(event_id TEXT PRIMARY KEY REFERENCES events(id), severity TEXT NOT NULL, rule_version TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS incidents(id TEXT PRIMARY KEY, entity TEXT NOT NULL, status TEXT NOT NULL, severity TEXT NOT NULL, created TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS evidence(incident_id TEXT REFERENCES incidents(id), event_id TEXT UNIQUE REFERENCES events(id), PRIMARY KEY(incident_id,event_id));
            CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp TEXT NOT NULL, actor TEXT NOT NULL, action TEXT NOT NULL, target TEXT NOT NULL, detail TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS behavior_windows(event_id TEXT PRIMARY KEY REFERENCES events(id), body TEXT NOT NULL, digest TEXT NOT NULL);
            CREATE INDEX IF NOT EXISTS event_correlation ON events(entity,epoch,source);
            """)
    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.path, timeout=10)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        try:
            with db:
                yield db
        finally:
            db.close()
    def audit(self, db, actor, action, target, detail):
        db.execute("INSERT INTO audit(timestamp,actor,action,target,detail) VALUES(?,?,?,?,?)",
                   (utcnow(),actor,action,target,canonical(detail)))
    def ingest(self, event, source, *, analysis=None):
        event, epoch = validate(event, source)
        behavior = event["event_type"] in {"behavior.anomaly","behavior.normal"}
        if behavior:
            if source!="Infrastructure" or not isinstance(analysis,dict) or type(analysis.get("alert")) is not bool or analysis["alert"]!=(event["event_type"]=="behavior.anomaly"):
                raise ValueError("Behaviour event requires internal analysis")
        elif analysis is not None:
            raise ValueError("Unexpected analysis")
        analysis_body=canonical(analysis) if behavior else None
        body = canonical(event)
        key = event["event_id"]
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            existing = db.execute("SELECT body,digest FROM events WHERE id=?", (key,)).fetchone()
            if existing:
                if existing["body"] != body or existing["digest"] != digest(body):
                    raise ValueError("Event ID conflict or integrity failure")
                if behavior:
                    stored=db.execute("SELECT body,digest FROM behavior_windows WHERE event_id=?",(key,)).fetchone()
                    if not stored or stored["body"]!=analysis_body or digest(stored["body"])!=stored["digest"]:
                        raise ValueError("Behaviour evidence conflict")
                return {"event_id": key, "duplicate": True}
            db.execute("INSERT INTO events VALUES(?,?,?,?,?,?,?,?)",
                       (key, source, event["event_type"], event["entity_id"], epoch, body, digest(body), utcnow()))
            if behavior:
                db.execute("INSERT INTO behavior_windows VALUES(?,?,?)",(key,analysis_body,digest(analysis_body)))
            self.audit(db, source, "event.accepted", key, {})
            severity = RULES.get((source, event["event_type"]))
            if not severity:
                return {"event_id": key, "duplicate": False, "alert": False}
            db.execute("INSERT INTO alerts VALUES(?,?,?)", (key,severity,RULE_VERSION))
            incident = None
            pairs = {"TradeShield": ("ModelFortress","release.denied"), "ModelFortress": ("TradeShield","identity.anomaly")}
            if (source,event["event_type"]) in {("TradeShield","identity.anomaly"),("ModelFortress","release.denied")}:
                other, kind = pairs[source]
                match = db.execute("""SELECT i.id,e.body,e.digest FROM events e JOIN evidence v ON v.event_id=e.id
                JOIN incidents i ON i.id=v.incident_id
                WHERE e.entity=? AND e.source=? AND e.kind=? AND ABS(e.epoch-?)<=300
                AND i.status IN ('open','investigating') AND e.digest IS NOT NULL
                ORDER BY ABS(e.epoch-?), e.id LIMIT 1""",
                (event["entity_id"],other,kind,epoch,epoch)).fetchone()
                if match and digest(match["body"]) == match["digest"]:
                    incident = match["id"]
                    db.execute("UPDATE incidents SET severity='critical' WHERE id=?", (incident,))
            correlated = incident is not None
            if incident is None:
                incident = str(uuid.uuid4())
                db.execute("INSERT INTO incidents VALUES(?,?,?,?,?)",
                           (incident,event["entity_id"],"open",severity,utcnow()))
            db.execute("INSERT INTO evidence VALUES(?,?)", (incident,key))
            self.audit(db, "rule-engine", "alert.linked", incident, {"event_id":key,"rule_version":RULE_VERSION})
            return {"event_id":key,"duplicate":False,"alert":True,"incident_id":incident,"correlated":correlated,"severity":"critical" if correlated else severity}
    def transition(self, incident_id, action, role):
        if not isinstance(incident_id,str) or not isinstance(action,str):
            raise ValueError("Invalid transition")
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT * FROM incidents WHERE id=?", (incident_id,)).fetchone()
            if not row:
                raise ValueError("Unknown incident")
            allowed = TRANSITIONS.get((row["status"], action))
            if not allowed:
                raise ValueError("Invalid incident state transition")
            if role != allowed[0]:
                raise PermissionError("Role not authorized")
            if action == "approve":
                evidence = db.execute("SELECT e.body,e.digest FROM events e JOIN evidence v ON v.event_id=e.id WHERE v.incident_id=?", (incident_id,)).fetchall()
                behavior_evidence=db.execute("SELECT e.kind,b.body,b.digest FROM events e JOIN evidence v ON v.event_id=e.id LEFT JOIN behavior_windows b ON b.event_id=e.id WHERE v.incident_id=? AND e.kind IN ('behavior.anomaly','behavior.normal')",(incident_id,)).fetchall()
                if not evidence or any(digest(e["body"]) != e["digest"] for e in evidence) or any(e["body"] is None or digest(e["body"])!=e["digest"] for e in behavior_evidence):
                    raise ValueError("Evidence integrity verification failed")
            db.execute("UPDATE incidents SET status=? WHERE id=?", (allowed[1],incident_id))
            self.audit(db,role,action,incident_id,{"from":row["status"],"to":allowed[1],"simulation":True})
            return {"incident_id":incident_id,"status":allowed[1],"simulation":True}
    def replay(self, scenario="correlation"):
        from .simulation import plan
        return [self.ingest(e,e["source"]) for e in plan(scenario)]
    def state(self):
        with self.connect() as db:
            db.execute("BEGIN")
            incidents = [dict(r) for r in db.execute("SELECT * FROM incidents ORDER BY created DESC LIMIT 100")]
            for i in incidents:
                i["evidence"] = [{"event":json.loads(r["body"]), "digest":r["digest"],"verified":digest(r["body"])==r["digest"]}
                    for r in db.execute("SELECT e.body,e.digest FROM events e JOIN evidence v ON v.event_id=e.id WHERE v.incident_id=? ORDER BY e.epoch,e.id",(i["id"],))]
            now=datetime.now(timezone.utc).replace(microsecond=0)
            start=now-timedelta(seconds=29)
            # Fractional-second UTC strings sort before the same second's +00:00.
            # Query uses a prefix lower bound to include that first second.
            counts={r["second"]:r["count"] for r in db.execute(
                "SELECT substr(observed,1,19) AS second,COUNT(*) AS count FROM events WHERE observed>=? GROUP BY second",
                (start.isoformat(timespec="seconds")[:19],))}
            recent=[{"second":(start+timedelta(seconds=i)).isoformat(timespec="seconds")[:19],
                     "count":counts.get((start+timedelta(seconds=i)).isoformat(timespec="seconds")[:19],0)} for i in range(30)]
            analytics = {
                "recent_seconds":recent,
                "snapshot_time":now.isoformat(),
                "sources": [dict(r) for r in db.execute("SELECT source,COUNT(*) AS count FROM events GROUP BY source ORDER BY source")],
                "severity": [dict(r) for r in db.execute("SELECT severity,COUNT(*) AS count FROM incidents GROUP BY severity ORDER BY severity")],
                "status": [dict(r) for r in db.execute("SELECT status,COUNT(*) AS count FROM incidents GROUP BY status ORDER BY status")],
                "assets": [dict(r) for r in db.execute("SELECT source,COUNT(*) AS events,COUNT(DISTINCT entity) AS entities FROM events GROUP BY source ORDER BY source")],
                "timeline": [dict(r) for r in db.execute("SELECT substr(observed,1,16) AS minute,COUNT(*) AS count FROM events GROUP BY minute ORDER BY minute DESC LIMIT 60")][::-1],
                "evidence_count": db.execute("SELECT COUNT(*) FROM evidence").fetchone()[0],
                "rules": [{"source":s,"type":k,"severity":v,"version":RULE_VERSION} for (s,k),v in sorted(RULES.items())]
            }
            return {"analytics":analytics,"metrics":{
                "events":db.execute("SELECT COUNT(*) FROM events").fetchone()[0],
                "alerts":db.execute("SELECT COUNT(*) FROM alerts").fetchone()[0],
                "open_incidents":db.execute("SELECT COUNT(*) FROM incidents WHERE status!='resolved'").fetchone()[0],
                "critical_open":db.execute("SELECT COUNT(*) FROM incidents WHERE severity='critical' AND status!='resolved'").fetchone()[0]},
                "behavior":[{"event_id":r["event_id"],"analysis":json.loads(r["body"]),"digest":r["digest"],"verified":digest(r["body"])==r["digest"]} for r in db.execute("SELECT b.* FROM behavior_windows b JOIN events e ON e.id=b.event_id ORDER BY e.observed DESC LIMIT 100")],
                "incidents":incidents,
                "events":[dict(r) for r in db.execute("SELECT id,source,kind,entity,observed FROM events ORDER BY observed DESC LIMIT 100")],
                "audit":[dict(r) for r in db.execute("SELECT * FROM audit ORDER BY id DESC LIMIT 100")]}
