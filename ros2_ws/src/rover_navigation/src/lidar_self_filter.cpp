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
//
// EXP_TERRAIN_005 (Oğuzhan 2026-12-03, "Eğimi tanıyan yakın alan"): with ground_filter.enabled the
// near-field ground, including a climbable ramp face, is also dropped before the 2D slice
// (ray_ground_filter.hpp); anything standing on that ground stays. Only this private cloud changes:
// map_projection and GLIM read the raw /sensors/lidar/points.

#include <array>
#include <cmath>
#include <cstring>
#include <memory>
#include <stdexcept>
#include <string>
#include <vector>

#include "rclcpp/rclcpp.hpp"
#include "rover_navigation/ray_ground_filter.hpp"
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

    ground_enabled_ = declare_parameter<bool>("ground_filter.enabled", false);
    RayGroundParams gp;
    gp.max_slope_deg = declare_parameter<double>("ground_filter.max_slope_deg", gp.max_slope_deg);
    gp.tolerance_m = declare_parameter<double>("ground_filter.tolerance_m", gp.tolerance_m);
    gp.window_m = declare_parameter<double>("ground_filter.window_m", gp.window_m);
    gp.band_m = declare_parameter<double>("ground_filter.band_m", gp.band_m);
    gp.range_m = declare_parameter<double>("ground_filter.range_m", gp.range_m);
    gp.bin_m = declare_parameter<double>("ground_filter.bin_m", gp.bin_m);
    gp.sector_deg = declare_parameter<double>("ground_filter.sector_deg", gp.sector_deg);
    gp.base_height_m = declare_parameter<double>("ground_filter.base_height_m", gp.base_height_m);
    gp.percentile = declare_parameter<double>("ground_filter.percentile", gp.percentile);
    gp.gap_m = declare_parameter<double>("ground_filter.gap_m", gp.gap_m);
    ground_ = std::make_unique<RayGroundFilter>(gp);

    const auto qos = rclcpp::SensorDataQoS();  // contract sensor_stream: best effort, keep last 5
    publisher_ = create_publisher<PointCloud2>("/lidar_self_filter/points", qos);
    subscription_ = create_subscription<PointCloud2>(
      "/sensors/lidar/points", qos, [this](PointCloud2::ConstSharedPtr msg) {on_cloud(*msg);});
    RCLCPP_INFO(
      get_logger(), "own-body box base_link min [%.3f, %.3f, %.3f] max [%.3f, %.3f, %.3f]",
      box_min_[0], box_min_[1], box_min_[2], box_max_[0], box_max_[1], box_max_[2]);
    RCLCPP_INFO(
      get_logger(), "near-field ground filter %s (max slope %.1f deg, band %.2f m, range %.1f m)",
      ground_enabled_ ? "ON" : "off", gp.max_slope_deg, gp.band_m, gp.range_m);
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
    std::vector<std::size_t> outside;  // indices of points outside the own-body box
    std::vector<float> base_xyz;      // their base_link coordinates (ground filter input)
    if (ground_enabled_) {
      outside.reserve(count);
      base_xyz.reserve(3 * count);
    }
    for (std::size_t i = 0; i < count; ++i, src += step) {
      float p[3];
      for (int a = 0; a < 3; ++a) {
        std::memcpy(&p[a], src + offset[a], sizeof(float));
      }
      bool inside = true;  // NaN/inf (no return) compare false and is never inside
      double b[3];
      for (int r = 0; r < 3; ++r) {
        b[r] = rotation_[3 * r] * p[0] + rotation_[3 * r + 1] * p[1] + rotation_[3 * r + 2] * p[2] + translation_[r];
        inside = inside && b[r] >= box_min_[r] && b[r] <= box_max_[r];
      }
      if (inside) {
        continue;
      }
      if (ground_enabled_) {
        outside.push_back(i);
        base_xyz.insert(base_xyz.end(), {static_cast<float>(b[0]), static_cast<float>(b[1]), static_cast<float>(b[2])});
      } else {
        std::memcpy(dst + kept * step, src, step);
        ++kept;
      }
    }
    if (ground_enabled_) {
      const auto ground = ground_->classify(base_xyz);
      const uint8_t * base = msg.data.data();
      for (std::size_t k = 0; k < outside.size(); ++k) {
        if (!ground[k]) {
          std::memcpy(dst + kept * step, base + outside[k] * step, step);
          ++kept;
        }
      }
    }
    out->data.resize(kept * step);
    out->width = static_cast<uint32_t>(kept);
    out->row_step = static_cast<uint32_t>(kept * step);
    publisher_->publish(std::move(out));
  }

  std::array<double, 3> box_min_{}, box_max_{}, translation_{};
  std::array<double, 9> rotation_{};
  bool ground_enabled_{false};
  std::unique_ptr<RayGroundFilter> ground_;
  rclcpp::Publisher<PointCloud2>::SharedPtr publisher_;
  rclcpp::Subscription<PointCloud2>::SharedPtr subscription_;
};

}  // namespace rover_navigation

RCLCPP_COMPONENTS_REGISTER_NODE(rover_navigation::LidarSelfFilter)
