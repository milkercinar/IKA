"""H1 (W14, found in EXP_GCS_008): the rover restarts and forgets its mission.

Before the fix the screen kept showing the old mission as running while the rover
card said "Beklemede". Now: rover idle for ORPHANED_AFTER_S and silent about a
running mission -> GS-side note orphaned_after_s, one warning event, not active.
"""

import pytest

from conftest import message, mission_status_data, raw, status_data

from gs_backend.main import ORPHANED_AFTER_S
from gs_backend.state import RoverState


class Clock:
    def __init__(self):
        self.t = 1_000_000.0

    def __call__(self):
        return self.t


@pytest.fixture
def clock():
    return Clock()


@pytest.fixture
def state(contract, clock):
    return RoverState(contract, clock=clock)


def feed(state, contract, key, data):
    state.ingest(contract[key], raw(message(data, rover_id=contract.rover_id)), False)


def test_restarted_rover_orphans_running_mission(state, contract, clock):
    feed(state, contract, "mission_status", mission_status_data("m1", "running"))
    feed(state, contract, "telemetry_status", status_data("autonomous"))
    clock.t += 3
    # the rover restarts: it comes back idle and never mentions m1 again
    feed(state, contract, "telemetry_status", status_data("idle"))
    clock.t += ORPHANED_AFTER_S - 1
    assert state.flag_orphaned(ORPHANED_AFTER_S) == []  # short idle: give it time
    clock.t += 2
    found = state.flag_orphaned(ORPHANED_AFTER_S)
    assert [m["mission_id"] for m in found] == ["m1"]
    assert state.flag_orphaned(ORPHANED_AFTER_S) == []  # only once
    mission = state.mission_list()[0]
    assert mission["orphaned_after_s"] == round(ORPHANED_AFTER_S)
    assert mission["state"] == "running"  # the rover's last word is kept


def test_mission_status_after_idle_keeps_it_active(state, contract, clock):
    feed(state, contract, "mission_status", mission_status_data("m2", "accepted"))
    feed(state, contract, "telemetry_status", status_data("idle"))
    clock.t += 1
    feed(state, contract, "mission_status", mission_status_data("m2", "running"))  # still talking about it
    clock.t += ORPHANED_AFTER_S + 1
    assert state.flag_orphaned(ORPHANED_AFTER_S) == []


def test_not_idle_or_finished_is_never_flagged(state, contract, clock):
    feed(state, contract, "mission_status", mission_status_data("m3", "running"))
    feed(state, contract, "telemetry_status", status_data("autonomous"))
    clock.t += 60
    assert state.flag_orphaned(ORPHANED_AFTER_S) == []
    feed(state, contract, "mission_status", mission_status_data("m3", "completed"))
    feed(state, contract, "telemetry_status", status_data("idle"))
    clock.t += 60
    assert state.flag_orphaned(ORPHANED_AFTER_S) == []


def test_rover_mentioning_it_again_clears_the_note(state, contract, clock):
    feed(state, contract, "mission_status", mission_status_data("m4", "running"))
    feed(state, contract, "telemetry_status", status_data("idle"))
    clock.t += ORPHANED_AFTER_S + 1
    assert len(state.flag_orphaned(ORPHANED_AFTER_S)) == 1
    feed(state, contract, "mission_status", mission_status_data("m4", "cancelled"))
    assert "orphaned_after_s" not in state.mission_list()[0]
