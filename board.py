"""One local, append-only discussion per reviewed run. No provider calls."""
from contextlib import closing, contextmanager
from datetime import datetime, timezone
from hashlib import sha256
import json
import sqlite3


KINDS = ("finding", "objection", "request", "proposal")


@contextmanager
def transaction(folder, *, write=False):
    """Serialize claims and human decisions across local CLI processes."""
    path = folder / "board.sqlite3"
    if not write and (not path.exists() or path.stat().st_size == 0):
        yield None
        return
    with closing(sqlite3.connect(path, timeout=5)) as db, db:
        if write:
            # A rejected first claim must not roll back the schema too.
            db.execute("CREATE TABLE IF NOT EXISTS posts (seq INTEGER PRIMARY KEY, "
                       "body TEXT NOT NULL, digest TEXT NOT NULL)")
        db.execute("BEGIN IMMEDIATE" if write else "BEGIN")
        yield db


def history(db, review):
    """Anchor posts to the exact review. Keep earlier objections visible."""
    events = []
    previous = review
    if db is not None:
        for seq, body, digest in db.execute("SELECT seq, body, digest FROM posts ORDER BY seq"):
            if sha256(body.encode()).hexdigest() != digest:
                raise ValueError(f"changed board record {seq}")
            event = json.loads(body)
            if seq != len(events) + 1 or event["seq"] != seq or event["previous"] != previous:
                raise ValueError(f"changed board record {seq} or wrong review")
            events.append(event)
            previous = digest
    return events, previous


def topics(events):
    result = {}
    for e in events:
        key = e["thread"]
        if e["kind"] == "open":
            result[key] = dict(thread=key, title=e["text"], opened_by=e["by"],
                               owner=None, status="open")
        item = result[key]
        item["last"] = e["seq"]
        if e["kind"] in ("claim", "release", "ready"):
            item["owner"] = e["by"] if e["kind"] == "claim" else None
            item["status"] = {"claim": "claimed", "release": "open", "ready": "review"}[e["kind"]]
        elif item["status"] == "review":
            # A correction or request after handoff needs fresh attention.
            item["status"] = "open"
    return result


def lookup(events, thread):
    try:
        return topics(events)[thread]
    except KeyError:
        raise ValueError("unknown thread") from None


def publish(folder, review, kind, by, text="", thread=None):
    """Anyone may contribute evidence. Only a claimant can release their task."""
    by, text = by.strip(), text.strip()
    if not by or len(by) > 48 or not by.isprintable():
        raise ValueError("use a short participant label")
    if kind not in (*KINDS, "open", "claim", "release", "ready"):
        raise ValueError("unknown message kind")
    if kind in (*KINDS, "open") and not 0 < len(text) <= 1200:
        raise ValueError("write 1 to 1200 characters, referencing longer evidence")
    with transaction(folder, write=True) as db:
        if (folder / "decision.json").exists():
            raise ValueError("a human decision closed this board")
        events, previous = history(db, review)
        seq = len(events) + 1
        if kind == "open":
            thread = seq
        else:
            item = lookup(events, thread)
            owner = item["owner"]
            if kind == "claim" and owner:
                raise ValueError(f"already claimed by {owner}")
            if kind == "claim" and item["status"] == "review":
                raise ValueError("ready for review, post new evidence or a question to reopen")
            if kind in ("release", "ready") and owner != by:
                raise ValueError("only the current claimant can release or hand off this task")
            if kind == "ready" and events[item["last"] - 1]["kind"] not in ("finding", "proposal"):
                raise ValueError("respond with a finding or proposal before handoff")
        event = dict(seq=seq, thread=thread, kind=kind, by=by, text=text,
                     utc=datetime.now(timezone.utc).isoformat(timespec="seconds"), previous=previous)
        body = json.dumps(event, sort_keys=True, ensure_ascii=False)
        db.execute("INSERT INTO posts VALUES (?, ?, ?)", (seq, body, sha256(body.encode()).hexdigest()))
    return dict(seq=seq, thread=thread)


def view(events, thread=None, since=0):
    """A list cursor and a thread cursor are independent positions in one log."""
    if not 0 <= since <= len(events):
        raise ValueError("cursor outside this board")
    if thread is None:
        return dict(cursor=len(events), threads=[t for t in topics(events).values() if t["last"] > since])
    item = lookup(events, thread)
    posts = [{k: e[k] for k in ("seq", "kind", "by", "text")}
             for e in events if e["thread"] == thread and e["seq"] > since and e["kind"] != "open"]
    return dict(**item, cursor=len(events), posts=posts)


def discussion(events, thread):
    """Freeze a single dispute for the next round without participant labels."""
    topic = lookup(events, thread)
    posts = [{"seq": e["seq"], "kind": e["kind"], "text": e["text"]}
             for e in events if e["thread"] == thread and e["kind"] in KINDS]
    if not posts:
        raise ValueError("collect a substantive post before discussion")
    return dict(thread=thread, title=topic["title"], through=topic["last"], posts=posts)


def arguments(parser):
    actions = parser.add_subparsers(dest="operation", required=True)
    for name in ("list", "read", "open", "claim", "release", "ready", "post"):
        command = actions.add_parser(name)
        if name not in ("list", "open"):
            command.add_argument("thread", type=int)
        if name in ("read", "list"):
            command.add_argument("--since", type=int, default=0)
        else:
            command.add_argument("by", help="self-reported participant label")
            if name == "post":
                command.add_argument("kind", choices=KINDS)
            if name in ("open", "post"):
                command.add_argument("text", help="a question or a short message")


def run(args, state):
    if "review" not in state:
        raise ValueError("collect independent answers and review them before opening a board")
    question = state["plan"]["study"]["question"]
    thread = getattr(args, "thread", None)
    if args.operation in ("list", "read"):
        data = view(state.get("board", []), thread, args.since)
        return dict(question=question, closed="decision" in state, **data)
    return publish(args.folder, state["review"]["sha256"], getattr(args, "kind", args.operation),
                   args.by, getattr(args, "text", ""), thread)
