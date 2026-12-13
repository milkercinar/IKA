// EscapeBackUp: Nav2 BackUp with the escape collision check (ADR 2026-12-10 "Sıkışmadan kaçış: EscapeBackUp").
// Same action (nav2_msgs/action/BackUp), same /cmd_vel_nav output through behavior_server; only the collision
// check differs: a simulated pose is refused when the footprint newly covers a lethal or unknown local-costmap
// cell compared with the escape's start pose (rover_navigation/escape_check.hpp). Nav2's BackUp refuses when the
// footprint touches such a cell anywhere, the standing pose included, so a rover whose nose already touches
// cells that turned lethal after it stopped could never back away (EXP_NAV_040 / EXP_NAV_044 layer dumps).

#include <algorithm>
#include <cmath>
#include <limits>
#include <memory>
#include <stdexcept>
#include <string>
#include <vector>

#include "nav2_behaviors/plugins/drive_on_heading.hpp"
#include "nav2_costmap_2d/costmap_subscriber.hpp"
#include "nav2_costmap_2d/footprint_subscriber.hpp"
#include "nav2_msgs/action/back_up.hpp"
#include "nav2_util/lifecycle_node.hpp"
#include "nav2_util/node_utils.hpp"
#include "nav2_util/robot_utils.hpp"
#include "pluginlib/class_list_macros.hpp"
#include "tf2/utils.h"

#include "rover_navigation/escape_check.hpp"

namespace rover_navigation
{

using nav2_behaviors::Status;
using BackUpAction = nav2_msgs::action::BackUp;

class EscapeBackUp : public nav2_behaviors::DriveOnHeading<BackUpAction>
{
public:
  Status onRun(const std::shared_ptr<const BackUpAction::Goal> command) override
  {
    if (command->target.y != 0.0 || command->target.z != 0.0) {
      RCLCPP_INFO(logger_, "EscapeBackUp in Y and Z not supported, will only move in X.");
      return Status::FAILED;
    }
    // As nav2_behaviors::BackUp: the goal gives a positive distance and speed, the motion is backwards.
    command_x_ = -std::fabs(command->target.x);
    command_speed_ = -std::fabs(command->speed);
    command_time_allowance_ = command->time_allowance;
    end_time_ = clock_->now() + command_time_allowance_;
    if (!nav2_util::getCurrentPose(initial_pose_, *tf_, global_frame_, robot_base_frame_, transform_tolerance_)) {
      RCLCPP_ERROR(logger_, "Initial robot pose is not available.");
      return Status::FAILED;
    }
    start_ = {initial_pose_.pose.position.x, initial_pose_.pose.position.y,
      tf2::getYaw(initial_pose_.pose.orientation)};
    return Status::SUCCEEDED;
  }

  Status onCycleUpdate() override
  {
    const rclcpp::Duration time_remaining = end_time_ - clock_->now();
    if (time_remaining.seconds() < 0.0 && command_time_allowance_.seconds() > 0.0) {
      stopRobot();
      RCLCPP_WARN(logger_, "Exceeded time allowance before reaching the EscapeBackUp goal - Exiting EscapeBackUp");
      return Status::FAILED;
    }
    geometry_msgs::msg::PoseStamped current_pose;
    if (!nav2_util::getCurrentPose(current_pose, *tf_, global_frame_, robot_base_frame_, transform_tolerance_)) {
      RCLCPP_ERROR(logger_, "Current robot pose is not available.");
      return Status::FAILED;
    }
    const double distance = std::hypot(
      initial_pose_.pose.position.x - current_pose.pose.position.x,
      initial_pose_.pose.position.y - current_pose.pose.position.y);
    feedback_->distance_traveled = distance;
    action_server_->publish_feedback(feedback_);
    if (distance >= std::fabs(command_x_)) {
      stopRobot();
      return Status::SUCCEEDED;
    }

    auto cmd_vel = std::make_unique<geometry_msgs::msg::Twist>();
    cmd_vel->linear.x = command_speed_;
    if (acceleration_limit_ != 0.0 && deceleration_limit_ != 0.0) {
      const double current_speed = last_vel_ == std::numeric_limits<double>::max() ? 0.0 : last_vel_;
      const double min_feasible = current_speed - acceleration_limit_ / cycle_frequency_;
      const double max_feasible = current_speed - deceleration_limit_ / cycle_frequency_;
      cmd_vel->linear.x = std::clamp(command_speed_, min_feasible, max_feasible);
      const double max_vel_to_stop = std::sqrt(-2.0 * deceleration_limit_ * (std::fabs(command_x_) - distance));
      if (max_vel_to_stop < std::fabs(cmd_vel->linear.x)) {
        cmd_vel->linear.x = -max_vel_to_stop;
      }
    }
    if (std::fabs(cmd_vel->linear.x) < minimum_speed_) {
      cmd_vel->linear.x = -minimum_speed_;
    }

    const Pose2 now{current_pose.pose.position.x, current_pose.pose.position.y,
      tf2::getYaw(current_pose.pose.orientation)};
    std::string why;
    if (!escapeFree(distance, cmd_vel->linear.x, now, why)) {
      stopRobot();
      RCLCPP_WARN(logger_, "EscapeBackUp: %s - Exiting EscapeBackUp", why.c_str());
      return Status::FAILED;
    }
    last_vel_ = cmd_vel->linear.x;
    vel_pub_->publish(std::move(cmd_vel));
    return Status::RUNNING;
  }

protected:
  void onConfigure() override
  {
    DriveOnHeading<BackUpAction>::onConfigure();
    auto node = std::dynamic_pointer_cast<nav2_util::LifecycleNode>(node_.lock());
    if (!node) {
      throw std::runtime_error{"EscapeBackUp needs the nav2_util::LifecycleNode behavior_server"};
    }
    std::string costmap_topic, footprint_topic;
    node->get_parameter("costmap_topic", costmap_topic);
    node->get_parameter("footprint_topic", footprint_topic);
    costmap_sub_ = std::make_unique<nav2_costmap_2d::CostmapSubscriber>(node, costmap_topic);
    footprint_sub_ = std::make_unique<nav2_costmap_2d::FootprintSubscriber>(
      node, footprint_topic, *tf_, robot_base_frame_, transform_tolerance_);
  }

  // Poses along the backward motion, as Nav2's DriveOnHeading simulates them, but from the first step on (the
  // standing pose is where the rover already is) and checked with newly_covered_free against the start pose.
  bool escapeFree(double distance, double speed, const Pose2 & now, std::string & why)
  {
    std::shared_ptr<nav2_costmap_2d::Costmap2D> costmap;
    try {
      costmap = costmap_sub_->getCostmap();
    } catch (const std::exception & error) {
      why = std::string("no local costmap (") + error.what() + ")";
      return false;
    }
    std::vector<geometry_msgs::msg::Point> footprint;
    std_msgs::msg::Header header;
    if (!footprint_sub_->getFootprintInRobotFrame(footprint, header)) {
      why = "no footprint";
      return false;
    }
    const double remaining = std::fabs(command_x_) - distance;
    const int max_cycles = static_cast<int>(cycle_frequency_ * simulate_ahead_time_);
    for (int cycle = 1; cycle <= max_cycles; ++cycle) {
      const double change = speed * (cycle / cycle_frequency_);
      if (remaining - std::fabs(change) <= 0.0) {
        break;
      }
      const Pose2 pose{now.x + change * std::cos(now.yaw), now.y + change * std::sin(now.yaw), now.yaw};
      nav2_costmap_2d::MapLocation cell{0, 0};
      unsigned char cost = 0;
      if (!newly_covered_free(*costmap, footprint, start_, pose, nav2_costmap_2d::LETHAL_OBSTACLE, &cell, &cost)) {
        // NAT_014 diagnosis: which cell (local costmap frame) and whether lethal (254) or unknown (255)
        double wx = 0.0, wy = 0.0;
        costmap->mapToWorld(cell.x, cell.y, wx, wy);
        why = "newly covered lethal or unknown cell behind (cost " + std::to_string(static_cast<int>(cost)) +
          " at " + std::to_string(wx) + ", " + std::to_string(wy) + "; rover " + std::to_string(now.x) + ", " +
          std::to_string(now.y) + ")";
        return false;
      }
    }
    return true;
  }

  Pose2 start_{0.0, 0.0, 0.0};
  std::unique_ptr<nav2_costmap_2d::CostmapSubscriber> costmap_sub_;
  std::unique_ptr<nav2_costmap_2d::FootprintSubscriber> footprint_sub_;
};

}  // namespace rover_navigation

PLUGINLIB_EXPORT_CLASS(rover_navigation::EscapeBackUp, nav2_core::Behavior)
