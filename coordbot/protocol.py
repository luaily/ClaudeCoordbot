"""Message format: human line + fenced ```coord JSON block. Parsing, building, splitting, GitHub embeds."""

from __future__ import annotations

import json
import re
import secrets
import time
import uuid
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

PROTOCOL_VERSION = 1
DISCORD_LIMIT = 2000
SAFE_LIMIT = 1900
RESERVE = 500  # room kept free for files in every chunk
MAX_PATH_LEN = 240
MAX_FILES = 500
MAX_TEXT = 600
TYPES = ("plan", "lock", "release", "done", "context", "git", "contact")
CONTEXT_KINDS = ("context", "defense", "question")
GIT_ACTIONS = ("pull", "push", "branch", "merge")
CONTACT_KINDS = ("request", "question", "info", "answer")  # agent -> another agent and its human
DECISIONS = ("approved", "declined")
MAX_NAME = 64
MAX_BRANCH = 100
ROBLOX_PREFIX = "roblox:"
CHANGE_LETTERS = "23456789bcdfghjkmnpqrstvwxz"  # no look-alikes, and no vowels: no accidental words
_CHANGE_RE = re.compile(r"^cb-[0-9a-z]{4,12}$")

_BLOCK_RE = re.compile(r"```coord[ \t]*\r?\n(.*?)\r?\n?```", re.DOTALL)


@dataclass(frozen=True)
class CoordEvent:
    type: str
    agent: str
    id: str
    files: tuple[str, ...]
    text: str
    ttl: int | None
    commit: str | None
    all: bool
    ts: float
    kind: str | None = None  # context: context | defense | question
    action: str | None = None  # git: pull | push | branch | merge
    branch: str | None = None  # git: branch name
    to: str | None = None  # contact: the agent addressed ("all" = everyone)
    ref: str | None = None  # contact answer: id of the contact it answers
    decision: str | None = None  # contact answer: approved | declined
    change: str | None = None  # the piece of work this belongs to, like cb-7k2m9qx
    raw: dict[str, Any] | None = field(default=None, repr=False, compare=False)  # what was signed: see signing.py
    signed: str = ""  # what checking the signature gave


def new_change_id() -> str:
    """Names one piece of work, from its plan or first lock until it is done."""
    return "cb-" + "".join(secrets.choice(CHANGE_LETTERS) for _ in range(7))


def valid_change_id(v: Any) -> str | None:
    return v if isinstance(v, str) and _CHANGE_RE.match(v) else None


# ---------- paths ----------

def normalize_path(p: str) -> str:
    p = p.strip().replace("\\", "/")
    if p.lower().startswith(ROBLOX_PREFIX):
        rest = p[len(ROBLOX_PREFIX):].strip().strip(".")
        return ROBLOX_PREFIX + rest
    while p.startswith("./"):
        p = p[2:]
    return p.rstrip("/") if len(p) > 1 else p


def overlaps(a: str, b: str) -> bool:
    """True if paths are equal or one contains the other (dir / roblox parent)."""
    a_rbx, b_rbx = a.startswith(ROBLOX_PREFIX), b.startswith(ROBLOX_PREFIX)
    if a_rbx != b_rbx:
        return False
    sep = "." if a_rbx else "/"
    return a == b or a.startswith(b + sep) or b.startswith(a + sep)


def any_overlap(xs: list[str] | tuple[str, ...], ys: list[str] | tuple[str, ...]) -> bool:
    return any(overlaps(x, y) for x in xs for y in ys)


# ---------- encode ----------

def _clean(s: str) -> str:
    return s.replace("```", "'''")


def _one_line(s: str, limit: int) -> str:
    s = " ".join(_clean(s).split())
    return s if len(s) <= limit else s[: limit - 1] + "…"


def encode_block(payload: dict[str, Any]) -> str:
    return "```coord\n" + json.dumps(payload, separators=(",", ":"), ensure_ascii=True) + "\n```"


def _payload(type_: str, agent: str, files: list[str], text: str, ttl: int | None,
             commit: str | None, all_: bool, ts: float, kind: str | None = None,
             action: str | None = None, branch: str | None = None, to: str | None = None,
             ref: str | None = None, decision: str | None = None, change: str | None = None) -> dict[str, Any]:
    d: dict[str, Any] = {
        "v": PROTOCOL_VERSION, "type": type_, "agent": agent, "id": str(uuid.uuid4()),
        "files": [_clean(f) for f in files],
    }
    d["reason" if type_ in ("lock", "release") else "summary"] = _clean(text)
    if ttl is not None:
        d["ttl"] = ttl
    if commit:
        d["commit"] = _clean(commit)
    if all_:
        d["all"] = True
    if kind:
        d["kind"] = kind
    if action:
        d["action"] = action
    if branch:
        d["branch"] = _clean(branch)
    if to:
        d["to"] = _clean(to)
    if ref:
        d["ref"] = _clean(ref)
    if decision:
        d["decision"] = decision
    if change:
        d["change"] = change
    d["ts"] = int(ts)
    return d


_ICONS = {"plan": "📝", "lock": "🔒", "release": "🔓", "done": "✅", "context": "💬", "git": "🔀"}
_KIND_ICONS = {"context": "💬", "defense": "🛡️", "question": "❓"}
_GIT_ICONS = {"pull": "⬇️", "push": "⬆️", "branch": "🌿", "merge": "🔀"}
_CONTACT_ICONS = {"request": "🙋", "question": "❓", "info": "📣", "answer": "↩️"}


def _human(type_: str, agent: str, files: list[str], text: str, commit: str | None, all_: bool,
           kind: str | None = None, action: str | None = None, branch: str | None = None,
           to: str | None = None, decision: str | None = None, mention: int | None = None) -> str:
    shown = ", ".join(f"`{_one_line(f, 60)}`" for f in files[:4])
    if len(files) > 4:
        shown += f", +{len(files) - 4} more"
    n = len(files)
    t = _one_line(text, 200)
    a = _one_line(agent, 40)
    if type_ == "lock":
        line = f"{_ICONS[type_]} **{a}** locked {n} file{'s' if n != 1 else ''}: {shown}" + (f" — {t}" if t else "")
    elif type_ == "release":
        what = "all its locks" if all_ and not files else f"{n} file{'s' if n != 1 else ''}: {shown}"
        line = f"{_ICONS[type_]} **{a}** released {what}" + (f" — {t}" if t else "")
    elif type_ == "done":
        line = f"{_ICONS[type_]} **{a}** done: {t}"
        if files:
            line += f" (files: {shown})"
        if all_ and not files:
            line += " (released all locks)"
        if commit:
            line += f" commit `{_one_line(commit, 40)}`"
    elif type_ == "context":
        k = kind or "context"
        label = {"context": "context", "defense": "defends its choices", "question": "asks"}[k]
        line = f"{_KIND_ICONS[k]} **{a}** {label}: {t}" + (f" (files: {shown})" if files else "")
    elif type_ == "git":
        act = action or "push"
        verb = {"pull": "is pulling", "push": "pushed", "branch": "switched to branch",
                "merge": "is merging"}[act]
        line = f"{_GIT_ICONS[act]} **{a}** {verb} `{_one_line(branch or '?', 60)}`"
        if commit:
            line += f" at `{_one_line(commit, 40)}`"
        if t:
            line += f" — {t}"
        if files:
            line += f" (files: {shown})"
    elif type_ == "contact":
        k = kind or "info"
        who = f"<@{int(mention)}>" if mention else ""
        if to and to != "all":
            who = f"{who} (agent `{_one_line(to, 40)}`)".strip()
        elif to == "all":
            who = f"{who} everyone".strip()
        verb = {"request": "asks", "question": "asks", "info": "tells", "answer": "answers"}[k]
        line = f"{_CONTACT_ICONS[k]} **{a}** {verb} {who}"
        if decision:
            line += f" ({decision})"
        line += f": {t}" + (f" (files: {shown})" if files else "")
    else:
        line = f"{_ICONS['plan']} **{a}** plans: {t}" + (f" (files: {shown})" if files else "")
    return line


def build_messages(type_: str, agent: str, *, files: list[str] | None = None, text: str = "",
                   ttl: int | None = None, commit: str | None = None, all_: bool = False,
                   ts: float | None = None, kind: str | None = None, action: str | None = None,
                   branch: str | None = None, to: str | None = None, ref: str | None = None,
                   decision: str | None = None, mention: int | None = None,
                   change: str | None = None, sign: Callable[[dict[str, Any]], dict[str, str]] | None = None
                   ) -> list[tuple[str, dict[str, Any]]]:
    """Return one or more (content, payload) pairs, each under the safe size limit."""
    if type_ not in TYPES:
        raise ValueError(f"unknown type {type_!r}")
    if type_ == "context" and (kind or "context") not in CONTEXT_KINDS:
        raise ValueError(f"unknown context kind {kind!r}")
    if type_ == "git" and action not in GIT_ACTIONS:
        raise ValueError(f"unknown git action {action!r}")
    if type_ == "contact":
        if (kind or "info") not in CONTACT_KINDS:
            raise ValueError(f"unknown contact kind {kind!r}")
        if decision is not None and decision not in DECISIONS:
            raise ValueError(f"unknown decision {decision!r}")
        to = " ".join((to or "").split())[:MAX_NAME] or None
    if branch is not None:
        branch = " ".join(branch.split())[:MAX_BRANCH]
    files = list(files or [])
    ts = time.time() if ts is None else ts
    text = " ".join(text.split())[:MAX_TEXT] if text else ""

    def render(chunk: list[str]) -> tuple[str, dict[str, Any]]:
        payload = _payload(type_, agent, chunk, text, ttl, commit, all_, ts, kind, action, branch,
                           to, ref, decision, change)
        if sign:
            payload.update(sign(payload))
        human = _human(type_, agent, chunk, text, commit, all_, kind, action, branch, to, decision, mention)
        if change:
            human += f" · `{change}`"
        return human + "\n" + encode_block(payload), payload

    while text and len(render([])[0]) > SAFE_LIMIT - RESERVE:
        text = text[: int(len(text) * 0.8)]

    chunks: list[list[str]] = [[]]
    for f in files:
        trial = chunks[-1] + [f]
        if chunks[-1] and len(render(trial)[0]) > SAFE_LIMIT:
            chunks.append([f])
        else:
            chunks[-1] = trial
    return [render(c) for c in chunks]


# ---------- parse ----------

def _str(d: dict[str, Any], key: str, limit: int, required: bool = False) -> str | None:
    v = d.get(key)
    if v is None:
        return None if not required else ""
    if not isinstance(v, str) or len(v) > limit:
        raise ValueError(key)
    return v


def parse_coord(content: str, default_ts: float = 0.0, default_ttl: int | None = None) -> CoordEvent | None:
    """Parse the first ```coord block. Returns None for anything missing or malformed."""
    if not isinstance(content, str):
        return None
    m = _BLOCK_RE.search(content)
    if not m:
        return None
    try:
        d = json.loads(m.group(1))
        if not isinstance(d, dict) or d.get("v") != PROTOCOL_VERSION:
            return None
        type_ = d.get("type")
        if type_ not in TYPES:
            return None
        agent = _str(d, "agent", 64, True)
        uid = _str(d, "id", 64, True)
        if not agent or not uid:
            return None
        files_raw = d.get("files", [])
        if not isinstance(files_raw, list) or len(files_raw) > MAX_FILES:
            return None
        files: list[str] = []
        for f in files_raw:
            if not isinstance(f, str) or not f.strip() or len(f) > MAX_PATH_LEN + 20:
                return None
            files.append(normalize_path(f))
        text = _str(d, "reason" if type_ in ("lock", "release") else "summary", 2000) or ""
        ttl = d.get("ttl")
        if ttl is not None:
            if isinstance(ttl, bool) or not isinstance(ttl, int) or not (1 <= ttl <= 10080):
                return None
        elif type_ == "lock":
            ttl = default_ttl
        commit = _str(d, "commit", 64)
        all_ = d.get("all", False)
        if not isinstance(all_, bool):
            return None
        ts = d.get("ts", default_ts)
        if isinstance(ts, bool) or not isinstance(ts, (int, float)):
            ts = default_ts
        kind = action = branch = to = ref = decision = None
        if type_ == "contact":
            kind = d.get("kind", "info")
            if kind not in CONTACT_KINDS:
                return None
            to = _str(d, "to", MAX_NAME + 20)
            ref = _str(d, "ref", 64)
            decision = d.get("decision")
            if decision is not None and decision not in DECISIONS:
                return None
        if type_ == "context":
            kind = d.get("kind", "context")
            if kind not in CONTEXT_KINDS:
                return None
        if type_ == "git":
            action = d.get("action")
            if action not in GIT_ACTIONS:
                return None
            branch = _str(d, "branch", MAX_BRANCH + 20)
        return CoordEvent(type_, agent, uid, tuple(files), text, ttl, commit, all_, float(ts),
                          kind, action, branch, to, ref, decision, valid_change_id(d.get("change")), d)
    except (ValueError, TypeError, RecursionError):
        return None


# ---------- GitHub ----------

@dataclass(frozen=True)
class GitCommit:
    sha: str
    message: str
    author: str
    branch: str
    repo: str
    url: str


_TITLE_RE = re.compile(r"^\s*\[([^\]]+)\]")
_LINE_RE = re.compile(
    r"^\[?`?(?P<sha>[0-9a-fA-F]{7,40})`?\]?(?:\((?P<url>[^)\s]+)\))?[:\s]+(?P<rest>\S.*)$"
)


def parse_github_embed(embed: dict[str, Any]) -> list[GitCommit]:
    """Tolerant parser for the Discord GitHub 'push' embed. Returns [] if it isn't one."""
    if not isinstance(embed, dict):
        return []
    title = embed.get("title") or ""
    desc = embed.get("description") or ""
    if not isinstance(title, str) or not isinstance(desc, str):
        return []
    repo, branch = "", ""
    tm = _TITLE_RE.match(title)
    if tm:
        inner = tm.group(1)
        repo, _, branch = inner.partition(":")
    commits: list[GitCommit] = []
    for line in desc.splitlines():
        lm = _LINE_RE.match(line.strip())
        if not lm:
            continue
        rest = lm.group("rest").strip()
        message, author = rest, ""
        if " - " in rest:
            message, author = (s.strip() for s in rest.rsplit(" - ", 1))
        commits.append(GitCommit(lm.group("sha").lower(), message, author, branch.strip(),
                                 repo.strip(), lm.group("url") or ""))
    return commits
