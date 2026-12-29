"""Signed actions: keys, and what counts in the channel."""
import json
import os
import stat
from dataclasses import replace
from pathlib import Path

import pytest

from coordbot import cli, signing
from coordbot.config import TeamKey, load_team
from coordbot.oauth import add_signing_key
from coordbot.protocol import DISCORD_LIMIT, MAX_TEXT, build_messages, parse_coord
from test_cli_fake import Channel, args, make, run

CASES = json.loads((Path(__file__).parent / "signing_cases.json").read_text(encoding="utf-8"))
TEAM = '# header\nproject = "p"\nchannel_id = 1\ntrusted_user_ids = [1, 2]\n'


def test_known_signatures():
    for c in CASES:
        assert signing.message(c["scope"], c["fields"]).decode("utf-8") == c["message"]
        assert signing.verify(c["key"], c["sig"], c["message"].encode())
        assert not signing.verify(c["key"], c["sig"], c["message"].encode() + b" ")


def test_fields_cannot_run_into_each_other():
    m = signing.message
    assert m("s", {"agent": "a", "text": "b"}) != m("s", {"agent": "ab"})
    assert m("s", {"files": ["a", "b"]}) != m("s", {"files": ["a,1:b"]})
    assert m("discord:1", {}) != m("discord:2", {})


def test_key_file_is_private_and_kept(tmp_path):
    path = tmp_path / "keys" / "p.key"
    one, two = signing.load(path), signing.load(path)
    assert one.public == two.public and signing.valid_key(one.public)
    assert signing.load(tmp_path / "keys" / "other.key").public != one.public
    assert path.read_text() not in one.public
    if os.name != "nt":
        assert stat.S_IMODE(path.stat().st_mode) == 0o600
    path.write_text("broken")
    with pytest.raises(signing.KeyProblem):
        signing.load(path)
    for bad in ("", None, "ed25519:x", one.public + "\n", one.public[:-1]):
        assert not signing.verify(bad, "x", b"")


def test_long_messages_still_fit(tmp_path):
    s = signing.load(tmp_path / "k")
    msgs = build_messages("lock", "a" * 64, text='"é' * MAX_TEXT, files=["x" * 230 + str(i) for i in range(30)],
                          change="cb-7k2m9qx", sign=lambda p: s.sign("discord:1", signing.fields_of(p)))
    for content, payload in msgs:
        assert len(content) <= DISCORD_LIMIT
        raw = parse_coord(content).raw
        assert raw == payload
        assert signing.verify(raw["key"], raw["sig"], signing.message("discord:1", signing.fields_of(raw)))


@pytest.fixture
def pair(tmp_path):
    """Two PCs in one channel. a's key is in team.toml."""
    folder = tmp_path / "repo" / ".coordbot"
    folder.mkdir(parents=True)
    (folder / "team.toml").write_text(TEAM)
    ch, team = Channel(), load_team(tmp_path / "repo")
    for n in "ab":
        (tmp_path / n).mkdir()
    a = make(tmp_path / "a", "a", 1, ch, team=team)
    add_signing_key(team.path, TeamKey("a", 1, signing.signer_for(a.cfg).public))
    team = load_team(tmp_path / "repo")
    a.cfg = replace(a.cfg, team=team)
    b = make(tmp_path / "b", "b", 2, ch, team=team)
    b.capture = True
    return ch, a, b


def lock(ctx, *files):
    return run(cli.cmd_lock(ctx, args(files=list(files), reason="r", ttl=30)))


def status(ctx):
    assert run(cli.cmd_status(ctx, args())) == 0
    return ctx.result


def test_listed_key_is_verified(pair):
    ch, a, b = pair
    assert lock(a, "src/x") == 0 and lock(b, "src/y") == 0
    run(b.sync())
    assert {lk["agent"]: lk["signed"] for lk in status(b)["locks"]} == {"a": "verified", "b": "signed"}
    assert not any("ignored" in n for n in b.result["setup"])


def test_stolen_token_cannot_release(pair):
    ch, a, b = pair
    assert lock(a, "src/x") == 0
    good = ch.msgs[-1]["content"]
    [(unsigned, _)] = build_messages("release", "a", files=["src/x"], all_=True)
    ch.add(1, unsigned)
    other = signing.load(b.cfg.config_path.parent / "thief.key")
    [(foreign, _)] = build_messages("release", "a", files=["src/x"], all_=True,
                                    sign=lambda p: other.sign("discord:1", signing.fields_of(p)))
    ch.add(1, foreign)
    ch.add(1, good.replace('"type":"lock"', '"type":"release"'))
    run(b.sync())
    assert [lk["file"] for lk in status(b)["locks"]] == ["src/x"]
    assert sum("ignored a release" in n for n in b.result["setup"]) == 3
    assert run(cli.cmd_release(a, args(files=[], all=True, reason=""))) == 0
    run(b.sync())
    assert status(b)["locks"] == []


def test_replayed_and_foreign_messages(pair):
    ch, a, b = pair
    assert lock(a, "src/x") == 0
    assert run(cli.cmd_release(a, args(files=["src/x"], all=False, reason=""))) == 0
    release = ch.msgs[-1]["content"]
    assert lock(a, "src/x") == 0
    ch.add(1, release)  # the same release again
    run(b.sync())
    assert [lk["file"] for lk in status(b)["locks"]] == ["src/x"]
    late = ch.add(1, release)
    late["ts"] += 3 * 86400
    b.db.conn.execute("DELETE FROM events")
    raw = parse_coord(release).raw
    assert signing.check(b.cfg, b.db, late, raw)[0] == signing.REJECTED
    assert signing.check(replace(b.cfg, channel_id=2), b.db, ch.msgs[1], raw)[0] == signing.REJECTED
    assert signing.check(b.cfg, b.db, ch.msgs[1], raw)[0] == signing.VERIFIED


def test_unverified_lock_still_counts(pair):
    ch, a, b = pair
    [(content, _)] = build_messages("lock", "a", files=["src/x"], text="r", ttl=30)
    ch.add(1, content)
    run(b.sync())
    assert run(cli.cmd_check(b, args(files=["src/x"]))) == 2
    assert "NOT VERIFIED" in b.text
    assert status(b)["locks"][0]["signed"] == "rejected"


def test_bots_without_a_key_work_as_before(pair):
    ch, a, b = pair
    [(content, _)] = build_messages("lock", "b", files=["src/y"], text="r", ttl=30)  # an older version
    ch.add(2, content)
    run(a.sync())
    assert a.db.active_locks()[0].signed == "unsigned"
    [(content, _)] = build_messages("release", "b", files=["src/y"])
    ch.add(2, content)
    run(a.sync())
    assert a.db.active_locks() == []


def test_key_command_and_team_file(pair):
    ch, a, b = pair
    path = b.cfg.team.path
    assert any("coordbot key add" in n for n in status(b)["setup"])
    assert run(cli.cmd_key(b, args(what=None))) == 0
    assert not b.result["listed"] and "key add" in b.text
    assert run(cli.cmd_key(b, args(what="add"))) == 0
    assert b.result["listed"] and b.result["file_changed"]
    text, team = path.read_text(), load_team(path.parent.parent)
    assert text.startswith("# header") and text.count("signing_keys = [") == 1
    assert {k.bot_id for k in team.signing_keys} == {1, 2}
    second = signing.load(path.parent.parent.parent / "second.key").public
    assert add_signing_key(path, TeamKey("b", 2, second)) and not add_signing_key(path, TeamKey("b", 2, second))
    assert len(load_team(path.parent.parent).keys_of(2)) == 2  # one person, two PCs
    b.cfg = replace(b.cfg, team=team)
    assert not any("signing key" in n for n in status(b)["setup"])
    private = (b.cfg.config_path.parent / "keys" / "p-1.key").read_text()
    assert private not in text and all(private not in m["content"] for m in ch.msgs)


def test_damaged_list_is_an_error(tmp_path):
    from coordbot.config import ConfigError

    (tmp_path / ".coordbot").mkdir()
    (tmp_path / ".coordbot" / "team.toml").write_text(TEAM + 'signing_keys = [{ bot_id = 1, key = "x" }]\n')
    with pytest.raises(ConfigError):
        load_team(tmp_path)
