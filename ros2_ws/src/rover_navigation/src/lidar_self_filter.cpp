// Remove the rover's own body and front module from the LiDAR cloud (ADR 2026-11-07 R7).
//
// The dome-forward LiDAR sees the front module (simulation: the ground-detector
// marker) right in front of the hull. Without this filter those self-returns land
// in the level /sensors/lidar/scan slice as a permanent obstacle ~0.7 m ahead,
// which Collision Monitor would treat as real (R8). Finite points inside the
// own-body box (base_link) are dropped; the rest is republished on the private
// /lidar_self_filter/points, consumed only by pointcloud_to_laserscan. Header,
// fields and stamp are kept, so the scan stamp still is the LiDAR stamp and the
// rover_vehicle freshness interlock sees a stopped filter as a stale scan.
//
// C++ component on purpose: a Python node lost ~8 % of the 10 Hz, ~2.7 MB clouds
// under simulation load (0.3-0.4 s scan gaps tripped the interlock), and even a
// separate C++ process lost clouds on the extra DDS hop. scan_projection.launch.py
// therefore composes it with pointcloud_to_laserscan in one container and the
// filtered cloud travels intra-process (zero copy).
// The box and the lidar_link mount come from scan_projection.launch.py
// (sandbox_dimensions.yaml, simulation-only until the real hull/module/mast are measured).

#include <array>
#include <cmath>
#include <cstring>
#include <memory>
#include <stdexcept>
#include <string>
#include <vector>

#include "rclcpp/rclcpp.hpp"
#include "rclcpp_components/register_node_macro.hpp"
#include "sensor_msgs/msg/point_cloud2.hpp"
#include "sensor_msgs/msg/point_field.hpp"

using sensor_msgs::msg::PointCloud2;
using sensor_msgs::msg::PointField;

namespace rover_navigation
{
namespace
{
std::array<double, 3> triple(rclcpp::Node & node, const std::string & name)
{
  const auto values = node.declare_parameter<std::vector<double>>(name, std::vector<double>{});
  if (values.size() != 3) {
    throw std::invalid_argument("parameter " + name + " needs exactly 3 values");
  }
  return {values[0], values[1], values[2]};
}
}  // namespace

class LidarSelfFilter : public rclcpp::Node
{
public:
  explicit LidarSelfFilter(const rclcpp::NodeOptions & options)
  : Node("lidar_self_filter", options)
  {
    box_min_ = triple(*this, "self_box_min");
    box_max_ = triple(*this, "self_box_max");
    translation_ = triple(*this, "lidar_xyz");
    const auto rpy = triple(*this, "lidar_rpy");
    // base_link <- lidar_link rotation from URDF fixed-axis roll/pitch/yaw.
    const double cr = std::cos(rpy[0]), sr = std::sin(rpy[0]);
    const double cp = std::cos(rpy[1]), sp = std::sin(rpy[1]);
    const double cy = std::cos(rpy[2]), sy = std::sin(rpy[2]);
    rotation_ = {
      cy * cp, cy * sp * sr - sy * cr, cy * sp * cr + sy * sr,
      sy * cp, sy * sp * sr + cy * cr, sy * sp * cr - cy * sr,
      -sp, cp * sr, cp * cr};

    const auto qos = rclcpp::SensorDataQoS();  // contract sensor_stream: best effort, keep last 5
    publisher_ = create_publisher<PointCloud2>("/lidar_self_filter/points", qos);
    subscription_ = create_subscription<PointCloud2>(
      "/sensors/lidar/points", qos, [this](PointCloud2::ConstSharedPtr msg) {on_cloud(*msg);});
    RCLCPP_INFO(
      get_logger(), "own-body box base_link min [%.3f, %.3f, %.3f] max [%.3f, %.3f, %.3f]",
      box_min_[0], box_min_[1], box_min_[2], box_max_[0], box_max_[1], box_max_[2]);
  }

private:
  void on_cloud(const PointCloud2 & msg)
  {
    if (msg.header.frame_id != "lidar_link") {
      RCLCPP_ERROR_THROTTLE(
        get_logger(), *get_clock(), 5000, "cloud frame '%s' is not lidar_link; dropping it",
        msg.header.frame_id.c_str());
      return;
    }
    if (msg.is_bigendian || msg.row_step != msg.width * msg.point_step) {
      RCLCPP_ERROR_THROTTLE(
        get_logger(), *get_clock(), 5000, "big-endian or padded PointCloud2 is not supported; dropping it");
      return;
    }
    std::array<int, 3> offset{-1, -1, -1};
    for (const auto & field : msg.fields) {
      const int axis = field.name == "x" ? 0 : field.name == "y" ? 1 : field.name == "z" ? 2 : -1;
      if (axis >= 0 && field.datatype == PointField::FLOAT32 && field.count == 1) {
        offset[axis] = static_cast<int>(field.offset);
      }
    }
    if (offset[0] < 0 || offset[1] < 0 || offset[2] < 0) {
      RCLCPP_ERROR_THROTTLE(get_logger(), *get_clock(), 5000, "cloud has no float32 x/y/z; dropping it");
      return;
    }

    auto out = std::make_unique<PointCloud2>();
    out->header = msg.header;
    out->height = 1;
    out->fields = msg.fields;
    out->is_bigendian = msg.is_bigendian;
    out->point_step = msg.point_step;
    out->is_dense = msg.is_dense;
    out->data.resize(msg.data.size());

    const std::size_t step = msg.point_step;
    const std::size_t count = static_cast<std::size_t>(msg.width) * msg.height;
    const uint8_t * src = msg.data.data();
    uint8_t * dst = out->data.data();
    std::size_t kept = 0;
    for (std::size_t i = 0; i < count; ++i, src += step) {
      float p[3];
      for (int a = 0; a < 3; ++a) {
        std::memcpy(&p[a], src + offset[a], sizeof(float));
      }
      bool inside = true;  // NaN/inf (no return) compare false and is never inside
      for (int r = 0; r < 3 && inside; ++r) {
        const double b = rotation_[3 * r] * p[0] + rotation_[3 * r + 1] * p[1] + rotation_[3 * r + 2] * p[2] +
          translation_[r];
        inside = b >= box_min_[r] && b <= box_max_[r];
      }
      if (!inside) {
        std::memcpy(dst + kept * step, src, step);
        ++kept;
      }
    }
    out->data.resize(kept * step);
    out->width = static_cast<uint32_t>(kept);
    out->row_step = static_cast<uint32_t>(kept * step);
    publisher_->publish(std::move(out));
  }

  std::array<double, 3> box_min_{}, box_max_{}, translation_{};
  std::array<double, 9> rotation_{};
  rclcpp::Publisher<PointCloud2>::SharedPtr publisher_;
  rclcpp::Subscription<PointCloud2>::SharedPtr subscription_;
};

}  // namespace rover_navigation

RCLCPP_COMPONENTS_REGISTER_NODE(rover_navigation::LidarSelfFilter)
