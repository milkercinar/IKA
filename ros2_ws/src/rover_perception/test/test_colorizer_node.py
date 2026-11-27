"""In-process ROS 2 test of colorizer_node.py with synthetic camera, image, cloud and static TF."""

import importlib.util
from pathlib import Path
import sys
import time

import numpy as np
import yaml

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
W, H = 640, 480


def make_messages(stamp, image_stamp):
    from geometry_msgs.msg import TransformStamped
    from sensor_msgs.msg import CameraInfo, Image, PointCloud2, PointField

    info = CameraInfo()
    info.header.stamp, info.header.frame_id = image_stamp, "camera_front_optical_frame"
    info.width, info.height, info.distortion_model = W, H, "plumb_bob"
    info.k = [320.0, 0.0, W / 2, 0.0, 320.0, H / 2, 0.0, 0.0, 1.0]
    info.d = [0.0] * 5
    pixels = np.zeros((H, W, 3), dtype=np.uint8)
    pixels[:, : W // 2] = (0, 0, 255)   # left half red (BGR)
    image = Image(height=H, width=W, encoding="bgr8", step=3 * W, data=pixels.tobytes())
    image.header.stamp, image.header.frame_id = image_stamp, "camera_front_optical_frame"
    # lidar_link is x-forward; camera optical is z-forward: points 5 m ahead, 1 m left, plus one behind.
    xyz = np.array([[5.0, 1.0, 0.0], [5.0, -1.0, 0.0], [-5.0, 0.0, 0.0]], dtype="<f4")
    cloud = PointCloud2(height=1, width=3, is_bigendian=False, point_step=12, row_step=36, is_dense=True,
                        fields=[PointField(name=n, offset=4 * i, datatype=7, count=1) for i, n in enumerate("xyz")],
                        data=xyz.tobytes())
    cloud.header.stamp, cloud.header.frame_id = stamp, "lidar_link"
    transforms = []
    for child, xyzw in (("lidar_link", (0.0, 0.0, 0.0, 1.0)),
                        ("camera_front_optical_frame", (-0.5, 0.5, -0.5, 0.5))):  # REP-103 body -> optical
        t = TransformStamped()
        t.header.frame_id, t.child_frame_id = "map", child
        t.transform.translation.x = 1.0
        t.transform.rotation.x, t.transform.rotation.y, t.transform.rotation.z, t.transform.rotation.w = xyzw
        transforms.append(t)
    return info, image, cloud, transforms

def single_endpoint(lookup, topic: str, executor, timeout_s: float = 10.0) -> list:
    """Endpoints of a topic once exactly one is visible. A node destroyed by an earlier test (in this or
    another test process) can stay in the DDS graph briefly; this was the intermittent "assert 2 == 1"."""
    deadline = time.time() + timeout_s
    endpoints = lookup(topic)
    while len(endpoints) != 1 and time.time() < deadline:
        executor.spin_once(timeout_sec=0.1)
        endpoints = lookup(topic)
    return endpoints



def test_colorized_points_contract_colours_and_policy():
    import rclpy
    from rclpy.executors import SingleThreadedExecutor
    from rclpy.node import Node
    from rclpy.qos import QoSProfile, ReliabilityPolicy
    from rclpy.time import Time
    from sensor_msgs.msg import CameraInfo, Image, PointCloud2
    import tf2_ros

    spec = importlib.util.spec_from_file_location("colorizer_node", Path(__file__).resolve().parents[1] / "scripts" / "colorizer_node.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    contract = yaml.safe_load((REPO / "compatibility" / "topic_contract.yaml").read_text(encoding="utf-8"))["topics"]

    rclpy.init()
    try:
        node = module.ColorizerNode(parameter_overrides=[
            rclpy.parameter.Parameter("topic_contract_file", value=str(REPO / "compatibility" / "topic_contract.yaml")),
            rclpy.parameter.Parameter("qos_profiles_file", value=str(REPO / "compatibility" / "qos_profiles.yaml")),
        ])
        probe = Node("colorizer_probe")
        received = []
        best_effort = QoSProfile(depth=5, reliability=ReliabilityPolicy.BEST_EFFORT)
        probe.create_subscription(PointCloud2, contract["colorized_points"]["name"], received.append, best_effort)
        pubs = {k: probe.create_publisher(t, contract[k]["name"], best_effort) for k, t in
                (("camera_front_info", CameraInfo), ("camera_front_image", Image), ("lidar_points", PointCloud2))}
        static = tf2_ros.StaticTransformBroadcaster(probe)
        executor = SingleThreadedExecutor()
        executor.add_node(node)
        executor.add_node(probe)

        def spin_for(seconds):
            # spin_once runs one callback per call; spin long enough for every subscription and TF.
            end = time.time() + seconds
            while time.time() < end:
                executor.spin_once(timeout_sec=0.01)

        def run(offset_s, wait_s):
            now = probe.get_clock().now()
            info, image, cloud, transforms = make_messages(now.to_msg(), Time(nanoseconds=now.nanoseconds + int(offset_s * 1e9)).to_msg())
            static.sendTransform(transforms)
            before = len(received)
            deadline = time.time() + wait_s
            while time.time() < deadline and len(received) == before:
                pubs["camera_front_info"].publish(info)
                pubs["camera_front_image"].publish(image)
                spin_for(0.1)
                pubs["lidar_points"].publish(cloud)
                spin_for(0.3)
            return received[before:]

        out = run(0.01, 60.0)  # generous for a cold first start
        assert out, f"no colorized cloud for a scan with an image 10 ms away; counters {dict(node.counters)}"
        msg = out[0]
        assert msg.header.frame_id == contract["colorized_points"]["frame"] == "map"
        assert [f.name for f in msg.fields] == ["x", "y", "z", "rgb"] and msg.point_step == 16
        records = np.frombuffer(bytes(msg.data), dtype=[("x", "<f4"), ("y", "<f4"), ("z", "<f4"), ("rgb", "<u4")])
        assert len(records) == 2                                    # point behind the camera dropped
        by_y = {round(float(r["y"])): int(r["rgb"]) for r in records}
        assert by_y == {1: 0xFF0000, -1: 0x000000}                 # left point red, right point black
        assert np.allclose(sorted(records["x"]), [6.0, 6.0])        # map = lidar + 1 m in x
        publishers = single_endpoint(node.get_publishers_info_by_topic, contract["colorized_points"]["name"], executor)
        assert len(publishers) == 1 and publishers[0].qos_profile.reliability == ReliabilityPolicy.BEST_EFFORT

        received.clear()
        assert not run(0.5, 3.0), "a scan whose nearest image is 500 ms away must not be published"
        assert node.counters["no_image_within_offset"] > 0
    finally:
        for created in (locals().get("probe"), locals().get("node")):
            if created is not None:
                created.destroy_node()
        rclpy.shutdown()
