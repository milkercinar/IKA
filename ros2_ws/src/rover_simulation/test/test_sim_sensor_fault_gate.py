"""Unit tests for the simulation-only sensor fault gate and its bridge remap (no Gazebo)."""

import importlib.util
from pathlib import Path

import pytest
import rclpy
from rclpy.parameter import Parameter

ROOT = Path(__file__).resolve().parents[1]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


gate = load("sim_sensor_fault_gate", ROOT / "scripts" / "sim_sensor_fault_gate.py")
world = load("world_launch", ROOT / "launch" / "world.launch.py")


@pytest.fixture
def node():
    rclpy.init()
    instance = gate.SimSensorFaultGate()
    instance.sent = []
    instance.pub.publish = instance.sent.append
    yield instance
    instance.destroy_node()
    rclpy.shutdown()


def test_forwards_bytes_unchanged_until_suspended(node):
    node.on_message(b"cloud-1")
    assert node.sent == [b"cloud-1"]
    assert node.set_parameters([Parameter("suspend", value=True)])[0].successful
    node.on_message(b"cloud-2")
    assert node.sent == [b"cloud-1"] and node.dropped == 1
    node.set_parameters([Parameter("suspend", value=False)])
    node.on_message(b"cloud-3")
    assert node.sent == [b"cloud-1", b"cloud-3"]


def test_default_bridge_is_direct_and_gate_only_moves_the_lidar():
    direct = world.bridge_entries(str(ROOT), False)
    gated = world.bridge_entries(str(ROOT), True)
    names = [e["ros_topic_name"] for e in direct]
    assert world.LIDAR_CONTRACT_TOPIC in names
    assert world.LIDAR_GATE_INPUT not in names
    changed = [(a["ros_topic_name"], b["ros_topic_name"]) for a, b in zip(direct, gated)
               if a["ros_topic_name"] != b["ros_topic_name"]]
    assert changed == [(world.LIDAR_CONTRACT_TOPIC, world.LIDAR_GATE_INPUT)]
