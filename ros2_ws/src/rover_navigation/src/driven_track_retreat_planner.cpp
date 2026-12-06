// EXP_NAV_017: Nav2 planner plugin "rover_navigation/DrivenTrackRetreat". It records the rover's own driven track
// (global costmap robot pose, map frame) and plans a retreat back along it; the goal is ignored. Used only by the
// operator goal tree's recovery (navigate_to_pose.xml) with the reversing RetreatPath controller. It reads no topic
// and publishes nothing of its own (planner_server publishes the plan as usual).
#include <chrono>
#include <cmath>
#include <memory>
#include <mutex>
#include <string>
#include <vector>

#include "geometry_msgs/msg/pose_stamped.hpp"
#include "nav2_core/global_planner.hpp"
#include "nav2_costmap_2d/costmap_2d_ros.hpp"
#include "nav2_util/node_utils.hpp"
#include "nav_msgs/msg/path.hpp"
#include "pluginlib/class_list_macros.hpp"
#include "rclcpp/rclcpp.hpp"
#include "rclcpp_lifecycle/lifecycle_node.hpp"
#include "rover_navigation/driven_track.hpp"
#include "tf2_ros/buffer.h"

namespace rover_navigation
{

class DrivenTrackRetreat : public nav2_core::GlobalPlanner
{
public:
  void configure(
    const rclcpp_lifecycle::LifecycleNode::WeakPtr & parent, std::string name,
    std::shared_ptr<tf2_ros::Buffer> /*tf*/,
    std::shared_ptr<nav2_costmap_2d::Costmap2DROS> costmap_ros) override
  {
    auto node = parent.lock();
    name_ = name;
    costmap_ros_ = costmap_ros;
    logger_ = node->get_logger();
    TrackParams p;
    auto param = [&](const std::string & key, double def) {
        nav2_util::declare_parameter_if_not_declared(node, name + "." + key, rclcpp::ParameterValue(def));
        return node->get_parameter(name + "." + key).as_double();
      };
    p.step_m = param("track_step_m", p.step_m);
    p.backtrack_window_m = param("backtrack_window_m", p.backtrack_window_m);
    p.backtrack_tolerance_m = param("backtrack_tolerance_m", p.backtrack_tolerance_m);
    p.jump_reset_m = param("jump_reset_m", p.jump_reset_m);
    p.max_length_m = param("max_track_length_m", p.max_length_m);
    p.on_track_tolerance_m = param("on_track_tolerance_m", p.on_track_tolerance_m);
    p.min_retreat_m = param("min_retreat_m", p.min_retreat_m);
    retreat_m_ = param("retreat_distance_m", 1.5);
    const double rate_hz = param("record_rate_hz", 5.0);
    track_ = DrivenTrack(p);
    timer_ = node->create_wall_timer(
      std::chrono::duration<double>(1.0 / rate_hz), [this]() {record();});
    timer_->cancel();
  }

  void cleanup() override {timer_.reset();}
  void activate() override {timer_->reset();}
  void deactivate() override {timer_->cancel();}

  nav_msgs::msg::Path createPlan(
    const geometry_msgs::msg::PoseStamped & start,
    const geometry_msgs::msg::PoseStamped & /*goal*/) override
  {
    nav_msgs::msg::Path path;
    path.header.frame_id = costmap_ros_->getGlobalFrameID();
    path.header.stamp = start.header.stamp;
    std::vector<TrackPoint> r;
    double trail = 0.0;
    {
      std::lock_guard<std::mutex> lock(mutex_);
      r = track_.retreat(start.pose.position.x, start.pose.position.y, retreat_m_);
      trail = track_.length();
    }
    if (r.empty()) {
      RCLCPP_WARN(
        logger_, "%s: no own driven track to retreat along at (%.2f, %.2f) (trail %.1f m)", name_.c_str(),
        start.pose.position.x, start.pose.position.y, trail);
      return path;  // empty: planner_server fails the request, the tree falls back to BackUp
    }
    double length = 0.0;
    for (std::size_t k = 0; k < r.size(); ++k) {
      if (k > 0) {
        length += std::hypot(r[k].x - r[k - 1].x, r[k].y - r[k - 1].y);
      }
      geometry_msgs::msg::PoseStamped pose;
      pose.header = path.header;
      pose.pose.position.x = r[k].x;
      pose.pose.position.y = r[k].y;
      const double yaw = DrivenTrack::driven_heading(r, k);
      pose.pose.orientation.z = std::sin(yaw / 2.0);
      pose.pose.orientation.w = std::cos(yaw / 2.0);
      path.poses.push_back(pose);
    }
    RCLCPP_WARN(
      logger_, "%s: retreat %.2f m back along the own driven track from (%.2f, %.2f) to (%.2f, %.2f)",
      name_.c_str(), length, r.front().x, r.front().y, r.back().x, r.back().y);
    return path;
  }

private:
  void record()
  {
    geometry_msgs::msg::PoseStamped pose;
    if (!costmap_ros_->getRobotPose(pose)) {
      return;
    }
    std::lock_guard<std::mutex> lock(mutex_);
    track_.add(pose.pose.position.x, pose.pose.position.y);
  }

  std::string name_;
  std::shared_ptr<nav2_costmap_2d::Costmap2DROS> costmap_ros_;
  rclcpp::Logger logger_{rclcpp::get_logger("DrivenTrackRetreat")};
  rclcpp::TimerBase::SharedPtr timer_;
  std::mutex mutex_;
  DrivenTrack track_;
  double retreat_m_ = 1.5;
};

}  // namespace rover_navigation

PLUGINLIB_EXPORT_CLASS(rover_navigation::DrivenTrackRetreat, nav2_core::GlobalPlanner)
