"""Signed actions: who really did this, and was it changed on the way?

Every PC makes its own Ed25519 key for every repository. The private half stays in ~/.coordbot/keys
and is never sent anywhere. The public half goes along with each action.

In a Discord channel, team.toml lists which keys count for which bot (`coordbot key add`). Once a bot
has a key there, actions in its name without a valid signature are ignored: its token alone is no
longer enough. The one exception is a lock, which still counts but is marked, because treating a
locked file as free is the worse mistake.
"""

from __future__ import annotations

import base64
import binascii
import hashlib
import os
import re
import time
from collections.abc import Mapping
from pathlib import Path
from typing import TYPE_CHECKING, Any

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

if TYPE_CHECKING:
    from .config import Config, Team
    from .db import Database

VERSION = "coordbot-1"
PREFIX = "ed25519:"
MAX_SKEW_S = 24 * 3600  # a PC's clock may be wrong; older signatures are somebody replaying them
FIELDS = ("type", "agent", "session", "change", "id", "ts", "text", "ttl", "commit", "kind", "action", "branch",
          "to", "ref", "decision", "all", "every")
VERIFIED, SIGNED, UNSIGNED, REJECTED = "verified", "signed", "unsigned", "rejected"
_KEY_RE = re.compile(r"^ed25519:[A-Za-z0-9_-]{43}$")


class KeyProblem(Exception):
    pass


def _text(v: Any) -> str:
    if v is None or v is False:
        return ""
    return "1" if v is True else str(v)


def message(scope: str, fields: Mapping[str, Any]) -> bytes:
    """The exact bytes that are signed: every field with its length in front, so none can run into the next.
    `scope` says where it counts, so a signature is worthless in another channel or project.
    server/src/signing.rs in coordbot full must build the same (shared/signing_cases.json)."""
    parts = [VERSION, scope, *(_text(fields.get(k)) for k in FIELDS), *fields.get("files", ())]
    raw = [p.encode("utf-8", "surrogatepass") for p in parts]
    return b"".join(b"%d:%s," % (len(p), p) for p in raw)


def _b64(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()


def _unb64(text: str) -> bytes:
    return base64.b64decode(text + "=" * (-len(text) % 4), altchars=b"-_", validate=True)


def valid_key(key: Any) -> bool:
    return isinstance(key, str) and _KEY_RE.match(key) is not None


def fingerprint(key: str) -> str:
    """Short name of a public key, for people."""
    return hashlib.sha256(_unb64(key.removeprefix(PREFIX))).hexdigest()[:8]


def verify(key: Any, sig: Any, data: bytes) -> bool:
    if not valid_key(key) or not isinstance(sig, str):
        return False
    try:
        Ed25519PublicKey.from_public_bytes(_unb64(key.removeprefix(PREFIX))).verify(_unb64(sig), data)
        return True
    except (InvalidSignature, ValueError, binascii.Error):
        return False


class Signer:
    """This PC's key for one repository."""

    def __init__(self, private: Ed25519PrivateKey) -> None:
        self._private = private
        self.public = PREFIX + _b64(private.public_key().public_bytes_raw())
        self.fingerprint = fingerprint(self.public)

    def sign(self, scope: str, fields: Mapping[str, Any]) -> dict[str, str]:
        return {"key": self.public, "sig": _b64(self._private.sign(message(scope, fields)))}


def key_path(config_path: Path, team: "Team | None", channel_id: int) -> Path:
    """One file per repository, next to the personal settings: never inside the project."""
    name = f"{team.project}-{channel_id}" if team else f"channel-{channel_id}"
    return config_path.parent / "keys" / f"{name}.key"


def load(path: Path) -> Signer:
    """The key in this file. The first time, a new one is made."""
    try:
        if not path.is_file():
            path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
            try:
                fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            except FileExistsError:
                pass  # another coordbot process was faster
            else:
                with os.fdopen(fd, "wb") as fh:
                    fh.write(_b64(Ed25519PrivateKey.generate().private_bytes_raw()).encode())
        for _ in range(20):
            raw = path.read_text(encoding="ascii").strip()
            if raw:
                break
            time.sleep(0.05)  # the faster one is still writing it
        return Signer(Ed25519PrivateKey.from_private_bytes(_unb64(raw)))
    except (ValueError, binascii.Error):
        raise KeyProblem(f"The signing key in {path} is damaged. Delete that file: a new key is made, and "
                         "`coordbot key` says what to do with it.") from None
    except OSError as exc:
        raise KeyProblem(f"Can't read or make the signing key {path}: {exc.strerror or exc}") from None


def signer_for(cfg: "Config") -> Signer:
    return load(key_path(cfg.config_path, cfg.team, cfg.channel_id))


# ---------- in a Discord channel ----------

def channel_scope(channel_id: int) -> str:
    return f"discord:{channel_id}"


def fields_of(payload: Mapping[str, Any]) -> dict[str, Any]:
    text = payload.get("reason") if payload.get("type") in ("lock", "release") else payload.get("summary")
    return {**payload, "text": text}


def _age(now: float, ts: Any) -> float:
    if isinstance(ts, bool) or not isinstance(ts, (int, float)) or ts != ts:
        return float("inf")
    return abs(now - ts)


def check(cfg: "Config", db: "Database", rec: Mapping[str, Any], raw: Mapping[str, Any]) -> tuple[str, str]:
    """(state, why) for one message in the channel. `raw` is its JSON, already checked by parse_coord."""
    author, key, sig = rec["author_id"], raw.get("key"), raw.get("sig")
    listed = cfg.team.keys_of(author) if cfg.team else frozenset()
    if key is None and sig is None:
        return (REJECTED, "it isn't signed") if listed else (UNSIGNED, "")
    if not verify(key, sig, message(channel_scope(cfg.channel_id), fields_of(raw))):
        return REJECTED, "its signature doesn't match its content"
    if db.uid_used(author, str(raw.get("id")), rec["id"]) or _age(rec["ts"], raw.get("ts")) > MAX_SKEW_S:
        return REJECTED, "it repeats an older message"
    if listed and key not in listed:
        return REJECTED, f"its key {fingerprint(str(key))} isn't in team.toml"
    return (VERIFIED if listed else SIGNED), ""
