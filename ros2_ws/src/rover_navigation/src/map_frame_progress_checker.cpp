// Nav2 progress checker on the robot pose in the map frame (EXP_TERRAIN_NAT_005 candidate, simulation evidence).
//
// controller_server hands its progress checker the robot pose in the local costmap frame (odom). Track odometry
// integrates the commanded track speed, so tracks slipping in place, on a stone under the hull or on loose ground,
// look like progress there: on the natural mountain the rover sat high-centred on a 0.18 m stone for 1800 s and
// FollowPath never failed, so the recovery round (clear, wait, back up) never ran (EXP_TERRAIN_NAT_003 mountain
// runs 1-3). GLIM's map pose held still (15 s windows: median 0.18 m, 97 % under 0.3 m).
// This checker is Nav2's PoseProgressChecker (same parameters and rules) fed with that pose transformed into
// global_frame (default map, the GLIM-corrected frame); without the transform it falls back to the given pose.
// Navigation behaviour only; no topic, frame or safety-chain change.

#include <memory>
#include <string>

#include "geometry_msgs/msg/pose_stamped.hpp"
#include "nav2_controller/plugins/pose_progress_checker.hpp"
#include "nav2_core/progress_checker.hpp"
#include "nav2_util/node_utils.hpp"
#include "pluginlib/class_list_macros.hpp"
#include "rclcpp/rclcpp.hpp"
#include "tf2/exceptions.h"
#include "tf2_geometry_msgs/tf2_geometry_msgs.hpp"
#include "tf2_ros/buffer.h"
#include "tf2_ros/transform_listener.h"

namespace rover_navigation
{

class MapFrameProgressChecker : public nav2_controller::PoseProgressChecker
{
public:
  void initialize(
    const rclcpp_lifecycle::LifecycleNode::WeakPtr & parent, const std::string & plugin_name) override
  {
    PoseProgressChecker::initialize(parent, plugin_name);
    auto node = parent.lock();
    nav2_util::declare_parameter_if_not_declared(
      node, plugin_name + ".global_frame", rclcpp::ParameterValue(std::string("map")));
    node->get_parameter(plugin_name + ".global_frame", global_frame_);
    logger_ = node->get_logger();
    tf_buffer_ = std::make_shared<tf2_ros::Buffer>(node->get_clock());
    tf_listener_ = std::make_shared<tf2_ros::TransformListener>(*tf_buffer_);
  }

  bool check(geometry_msgs::msg::PoseStamped & current_pose) override
  {
    if (current_pose.header.frame_id == global_frame_) {
      return PoseProgressChecker::check(current_pose);
    }
    geometry_msgs::msg::PoseStamped latest = current_pose;
    latest.header.stamp = rclcpp::Time(0);  // the newest map -> odom; never block the control loop
    geometry_msgs::msg::PoseStamped in_global;
    try {
      in_global = tf_buffer_->transform(latest, global_frame_);
    } catch (const tf2::TransformException & ex) {
      RCLCPP_WARN_THROTTLE(
        logger_, *clock_, 5000, "progress in %s unavailable (%s); using the %s pose", global_frame_.c_str(),
        ex.what(), current_pose.header.frame_id.c_str());
      return PoseProgressChecker::check(current_pose);
    }
    return PoseProgressChecker::check(in_global);
  }

private:
  std::string global_frame_{"map"};
  rclcpp::Logger logger_{rclcpp::get_logger("map_frame_progress_checker")};
  std::shared_ptr<tf2_ros::Buffer> tf_buffer_;
  std::shared_ptr<tf2_ros::TransformListener> tf_listener_;
};

}  // namespace rover_navigation

PLUGINLIB_EXPORT_CLASS(rover_navigation::MapFrameProgressChecker, nav2_core::ProgressChecker)
