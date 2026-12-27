"""
tests/test_room_warm_gives_way.py
---------------------------------
S-109-Req-1: a room view draw goes ahead of the background warms. While a draw is in flight
(``server.app._drawing``) a warm waits at its next give-way (``_give_way``, and each Python call
of the floor warm under ``_warm_trace``), then goes on once the draw ends; a draw that never
ends holds it ``WARM_YIELD_MAX`` at most, once.
"""

from __future__ import annotations

import sys
import threading
import time

import pytest

import server.app as app_module


def _work(n: int) -> int:
    return sum(range(n))


def test_a_warm_waits_for_a_draw_then_goes_on():
    started, drawn, done = threading.Event(), threading.Event(), []

    def warm():
        started.set()
        drawn.wait(5)
        sys.settrace(app_module._warm_trace)
        try:
            _work(10)                       # a Python call: it gives way here
            done.append(time.perf_counter())
        finally:
            sys.settrace(None)

    with app_module._drawing():
        t = threading.Thread(target=warm)
        t.start()
        started.wait(5)
        drawn.set()
        time.sleep(0.3)
        assert not done, "the warm went on while a room was being drawn"
        end = time.perf_counter()
    t.join(5)
    assert done and done[0] >= end
    assert app_module._DRAWS == 0


@pytest.mark.timed
def test_no_draw_no_wait_and_a_stuck_draw_holds_a_warm_once(monkeypatch):
    t0 = time.perf_counter()
    app_module._give_way()
    assert time.perf_counter() - t0 < 0.05
    monkeypatch.setattr(app_module, "WARM_YIELD_MAX", 0.2)
    with app_module._drawing():
        t0 = time.perf_counter()
        app_module._give_way()              # waits the guard out
        assert time.perf_counter() - t0 >= 0.19
        t0 = time.perf_counter()
        app_module._give_way()              # and not again for the same run of draws
        assert time.perf_counter() - t0 < 0.05
