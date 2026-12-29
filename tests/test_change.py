"""One id for one piece of work, on every message about it."""
import re

import pytest

from coordbot import cli
from coordbot.protocol import build_messages, new_change_id, parse_coord, valid_change_id
from test_cli_fake import Channel, args, make, run


def ids(ch):
    return [parse_coord(m["content"]).change for m in ch.msgs]


def test_ids():
    assert len({new_change_id() for _ in range(200)}) == 200
    assert all(valid_change_id(new_change_id()) for _ in range(50))
    for bad in (None, 5, "", "cb-", "cb-ABCD", "cb-ab`cd", "x" * 40):
        assert valid_change_id(bad) is None
    [(content, payload)] = build_messages("plan", "a", text="x", change="cb-7k2m9qx")
    assert content.split("\n")[0].endswith("`cb-7k2m9qx`") and payload["change"] == "cb-7k2m9qx"
    odd = content.replace('"change":"cb-7k2m9qx"', '"change":"<@&1>"')
    assert parse_coord(odd).change is None  # shown nowhere, and the message still counts
    [(content, _)] = build_messages("plan", "a", text="x")
    assert parse_coord(content).change is None  # from older versions


def test_one_id_from_plan_to_done(tmp_path):
    ch = Channel()
    a, b = make(tmp_path, "a", 1, ch), make(tmp_path, "b", 2, ch)
    assert run(cli.cmd_git(a, args(action="pull", branch="main", commit=None, summary="", files=[]))) == 0
    assert run(cli.cmd_plan(a, args(summary="roof", files=["src/x"]))) == 0
    assert run(cli.cmd_lock(a, args(files=["src/x"], reason="roof", ttl=30))) == 0
    assert run(cli.cmd_context(a, args(message="note", kind="context", files=[]))) == 0
    b.capture = True
    run(b.sync())
    assert run(cli.cmd_status(b, args())) == 0
    [lock] = b.result["locks"]
    assert run(cli.cmd_done(a, args(summary="ok", files=["src/x"], commit=None, all=False))) == 0
    first = ids(ch)
    assert first[0] is None and first[1] and set(first[1:]) == {first[1]}  # a pull before the plan has none
    assert lock["change"] == first[1] and first[1] in b.text

    assert run(cli.cmd_lock(a, args(files=["src/y"], reason="door", ttl=30))) == 0
    assert run(cli.cmd_release(a, args(files=[], all=True, reason=""))) == 0
    assert run(cli.cmd_plan(a, args(summary="wall", files=[]))) == 0
    door, gone, wall = ids(ch)[-3:]
    assert door == gone and len({first[1], door, wall}) == 3

    run(b.sync())
    assert run(cli.cmd_log(b, args(n=5, change=first[1]))) == 0
    assert [r["type"] for r in b.result["actions"]] == ["plan", "lock", "context", "done"]
    with pytest.raises(cli.UsageProblem):
        run(cli.cmd_log(b, args(n=5, change="roof")))


def test_ids_are_reported_and_old_work_lends_none(tmp_path):
    ch = Channel()
    a = make(tmp_path, "a", 1, ch)
    a.capture = True
    assert run(cli.cmd_plan(a, args(summary="roof", files=[]))) == 0
    old = a.result["change"]
    assert re.search(rf"Change: {old}$", a.text)
    a.db.set_meta("change_used", "0")
    assert run(cli.cmd_lock(a, args(files=["src/x"], reason="door", ttl=30))) == 0
    assert a.result["change"] != old
