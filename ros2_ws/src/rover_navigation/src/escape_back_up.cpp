// EscapeBackUp: Nav2 BackUp with the escape collision check (ADR 2026-12-10 "Sıkışmadan kaçış: EscapeBackUp").
// Same action (nav2_msgs/action/BackUp), same /cmd_vel_nav output through behavior_server; only the collision
// check differs: a simulated pose is refused when the footprint newly covers a lethal or unknown local-costmap
// cell compared with the escape's start pose (rover_navigation/escape_check.hpp). Nav2's BackUp refuses when the
// footprint touches such a cell anywhere, the standing pose included, so a rover whose nose already touches
// cells that turned lethal after it stopped could never back away (EXP_NAV_040 / EXP_NAV_044 layer dumps).
//
// EscapeDriveOnHeading (EXP_NAV_077, DECISIONS 2026-12-20 "İleri kaçış"): the same escape forwards, with
// nav2_msgs/action/DriveOnHeading. The operator trees try it only when EscapeBackUp is refused, e.g. a rover
// standing across a 3 m corridor between two 1 m platforms with its tail at one wall foot (EXP_NAV_076 slopes 9:
// backing refused, the turn refused by rover_vehicle's turning-sweep gate, all six retries spent in 29 s).
// rover_vehicle's forward map gate and front stop zone stay in force.
//
// No repeat without progress (EXP_NAV_078): both escapes share the pose where the last one that moved ended; a new
// escape is refused while the rover still stands there (repeat_without_progress in escape_check.hpp).
//
// Bounded repeat (EXP_NAV_081 candidate, TASARIM_SIKISMA_2027-01.md): parameter <name>.repeat_without_progress_max
// (default 0). A second EscapeBackUp instance with a positive value is used by the operator tree only while the planner
// has a full path to the goal.
//
// Escape direction (EXP_NAV_080, DECISIONS 2026-12-20 "İleri Kaçış", 2026-12-22 third addendum): EscapeBackUp gives
// way to EscapeDriveOnHeading when driving forwards is free and ends farther from the nearest lethal cell than
// backing would (prefer_forward in escape_check.hpp). A rover facing a pit or ditch edge still backs away.

#include <algorithm>
#include <cmath>
#include <limits>
#include <memory>
#include <mutex>
#include <stdexcept>
#include <string>
#include <vector>

#include "nav2_behaviors/plugins/drive_on_heading.hpp"
#include "nav2_costmap_2d/costmap_subscriber.hpp"
#include "nav2_costmap_2d/footprint_subscriber.hpp"
#include "nav2_msgs/action/back_up.hpp"
#include "nav2_msgs/action/drive_on_heading.hpp"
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
using DriveOnHeadingAction = nav2_msgs::action::DriveOnHeading;

// EXP_NAV_078: no repeat without progress. Shared by EscapeBackUp and EscapeDriveOnHeading (one behavior_server).
constexpr double kRepeatWindowS = 120.0;
constexpr double kRepeatMinMoveM = 0.10;
constexpr double kRepeatMinTurnRad = 0.26;  // 15 deg
constexpr double kRememberMinMoveM = 0.05;
// EXP_NAV_080: lethal cells within this radius of the rover count for the escape direction; forwards wins only
// when it leaves more than the margin of extra clearance (one local costmap cell).
constexpr double kClearanceRadiusM = 1.5;
constexpr double kClearanceMarginM = 0.05;

struct LastEscape
{
  std::mutex mutex;
  bool valid{false};
  Pose2 end{0.0, 0.0, 0.0};
  rclcpp::Time stamp;
  int repeats{0};  // EXP_NAV_081 candidate: escapes in a row without progress (repeat_allowed)
};

LastEscape & last_escape()
{
  static LastEscape state;
  return state;
}

// Direction: -1 backwards (EscapeBackUp), +1 forwards (EscapeDriveOnHeading). The goal gives a positive distance
// and speed in both cases, as nav2_behaviors::BackUp takes them.
template<typename ActionT, int Direction>
class EscapeDrive : public nav2_behaviors::DriveOnHeading<ActionT>
{
  static_assert(Direction == 1 || Direction == -1, "Direction is +1 (forwards) or -1 (backwards)");

public:
  Status onRun(const std::shared_ptr<const typename ActionT::Goal> command) override
  {
    skip_ = false;
    no_progress_ = false;
    if (command->target.y != 0.0 || command->target.z != 0.0) {
      RCLCPP_INFO(this->logger_, "%s in Y and Z not supported, will only move in X.", name());
      return Status::FAILED;
    }
    this->command_x_ = Direction * std::fabs(command->target.x);
    this->command_speed_ = Direction * std::fabs(command->speed);
    this->command_time_allowance_ = command->time_allowance;
    this->end_time_ = this->clock_->now() + this->command_time_allowance_;
    if (!nav2_util::getCurrentPose(
        this->initial_pose_, *this->tf_, this->global_frame_, this->robot_base_frame_,
        this->transform_tolerance_))
    {
      RCLCPP_ERROR(this->logger_, "Initial robot pose is not available.");
      return Status::FAILED;
    }
    start_ = {this->initial_pose_.pose.position.x, this->initial_pose_.pose.position.y,
      tf2::getYaw(this->initial_pose_.pose.orientation)};
    {
      auto & last = last_escape();
      std::lock_guard<std::mutex> lock(last.mutex);
      if (last.valid && last.stamp.get_clock_type() == this->clock_->now().get_clock_type()) {
        const double age = (this->clock_->now() - last.stamp).seconds();
        no_progress_ =
          repeat_without_progress(last.end, age, start_, kRepeatWindowS, kRepeatMinMoveM, kRepeatMinTurnRad);
        if (!repeat_allowed(no_progress_, last.repeats, max_repeats_)) {
          // EXP_NAV_079: SUCCEEDED without moving, not FAILED. A failed recovery ends the whole RecoveryNode
          // (EXP_NAV_078 slopes 2: the goal aborted 7 s after the first escape, 4.98 m from the goal); the
          // remaining recovery rounds (clear, wait, replanning) still run, only the repeated motion is left out.
          RCLCPP_WARN(
            this->logger_, "%s: no progress since the last escape %.0f s ago (rover %.2f, %.2f) - not repeated",
            name(), age, start_.x, start_.y);
          skip_ = true;
          return Status::SUCCEEDED;
        }
      }
    }
    if (Direction < 0) {
      // EXP_NAV_080: back up only when that does not close in on a lethal cell more than driving forwards would;
      // otherwise refuse, and the operator trees' Fallback runs EscapeDriveOnHeading (same newly-covered check).
      std::string why;
      if (forwardOpensSpace(why)) {
        RCLCPP_WARN(this->logger_, "%s: %s - forwards instead", name(), why.c_str());
        return Status::FAILED;
      }
    }
    {
      // EXP_NAV_081 candidate: counted only when the escape is about to move (not when it gives way forwards).
      auto & last = last_escape();
      std::lock_guard<std::mutex> lock(last.mutex);
      last.repeats = count_escape(no_progress_, last.repeats);
      if (no_progress_) {
        RCLCPP_WARN(
          this->logger_, "%s: no progress since the last escape (rover %.2f, %.2f) - repeat %d of %d (full path"
          " to the goal)", name(), start_.x, start_.y, last.repeats, max_repeats_);
      }
    }
    return Status::SUCCEEDED;
  }

  Status onCycleUpdate() override
  {
    if (skip_) {  // EXP_NAV_079: not repeated, finished without a command
      skip_ = false;
      return Status::SUCCEEDED;
    }
    const rclcpp::Duration time_remaining = this->end_time_ - this->clock_->now();
    if (time_remaining.seconds() < 0.0 && this->command_time_allowance_.seconds() > 0.0) {
      this->stopRobot();
      RCLCPP_WARN(this->logger_, "Exceeded time allowance before reaching the %s goal - Exiting %s", name(), name());
      return Status::FAILED;
    }
    geometry_msgs::msg::PoseStamped current_pose;
    if (!nav2_util::getCurrentPose(
        current_pose, *this->tf_, this->global_frame_, this->robot_base_frame_, this->transform_tolerance_))
    {
      RCLCPP_ERROR(this->logger_, "Current robot pose is not available.");
      return Status::FAILED;
    }
    const double distance = std::hypot(
      this->initial_pose_.pose.position.x - current_pose.pose.position.x,
      this->initial_pose_.pose.position.y - current_pose.pose.position.y);
    this->feedback_->distance_traveled = distance;
    this->action_server_->publish_feedback(this->feedback_);
    if (distance >= std::fabs(this->command_x_)) {
      this->stopRobot();
      remember(current_pose, distance);
      return Status::SUCCEEDED;
    }

    // Speed ramp as nav2_behaviors::DriveOnHeading, written for the travel direction.
    auto cmd_vel = std::make_unique<geometry_msgs::msg::Twist>();
    const double speed = std::fabs(this->command_speed_);
    double out = speed;
    if (this->acceleration_limit_ != 0.0 && this->deceleration_limit_ != 0.0) {
      const double current = this->last_vel_ == std::numeric_limits<double>::max() ? 0.0 :
        Direction * this->last_vel_;
      const double min_feasible = current + this->deceleration_limit_ / this->cycle_frequency_;
      const double max_feasible = current + this->acceleration_limit_ / this->cycle_frequency_;
      out = std::clamp(speed, min_feasible, max_feasible);
      const double max_vel_to_stop = std::sqrt(
        -2.0 * this->deceleration_limit_ * (std::fabs(this->command_x_) - distance));
      if (max_vel_to_stop < std::fabs(out)) {
        out = max_vel_to_stop;
      }
    }
    if (std::fabs(out) < this->minimum_speed_) {
      out = this->minimum_speed_;
    }
    cmd_vel->linear.x = Direction * std::fabs(out);

    const Pose2 now{current_pose.pose.position.x, current_pose.pose.position.y,
      tf2::getYaw(current_pose.pose.orientation)};
    std::string why;
    if (!escapeFree(distance, cmd_vel->linear.x, now, why)) {
      this->stopRobot();
      remember(current_pose, distance);
      RCLCPP_WARN(this->logger_, "%s: %s - Exiting %s", name(), why.c_str(), name());
      return Status::FAILED;
    }
    this->last_vel_ = cmd_vel->linear.x;
    this->vel_pub_->publish(std::move(cmd_vel));
    return Status::RUNNING;
  }

protected:
  static const char * name() {return Direction < 0 ? "EscapeBackUp" : "EscapeDriveOnHeading";}

  // EXP_NAV_078: an escape that moved the rover is remembered where it ended.
  void remember(const geometry_msgs::msg::PoseStamped & pose, double distance)
  {
    if (distance < kRememberMinMoveM) {
      return;
    }
    auto & last = last_escape();
    std::lock_guard<std::mutex> lock(last.mutex);
    last.valid = true;
    last.end = {pose.pose.position.x, pose.pose.position.y, tf2::getYaw(pose.pose.orientation)};
    last.stamp = this->clock_->now();
  }

  void onConfigure() override
  {
    nav2_behaviors::DriveOnHeading<ActionT>::onConfigure();
    auto node = std::dynamic_pointer_cast<nav2_util::LifecycleNode>(this->node_.lock());
    if (!node) {
      throw std::runtime_error{std::string(name()) + " needs the nav2_util::LifecycleNode behavior_server"};
    }
    // EXP_NAV_081 candidate: 0 (default) = no repeat without progress, as EXP_NAV_078.
    const std::string repeat_param = this->behavior_name_ + ".repeat_without_progress_max";
    nav2_util::declare_parameter_if_not_declared(node, repeat_param, rclcpp::ParameterValue(0));
    node->get_parameter(repeat_param, max_repeats_);
    max_repeats_ = std::max(0, max_repeats_);
    std::string costmap_topic, footprint_topic;
    node->get_parameter("costmap_topic", costmap_topic);
    node->get_parameter("footprint_topic", footprint_topic);
    costmap_sub_ = std::make_unique<nav2_costmap_2d::CostmapSubscriber>(node, costmap_topic);
    footprint_sub_ = std::make_unique<nav2_costmap_2d::FootprintSubscriber>(
      node, footprint_topic, *this->tf_, this->robot_base_frame_, this->transform_tolerance_);
  }

  // Poses along the motion, as Nav2's DriveOnHeading simulates them, but from the first step on (the standing
  // pose is where the rover already is) and checked with newly_covered_free against the start pose.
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
    const double remaining = std::fabs(this->command_x_) - distance;
    const int max_cycles = static_cast<int>(this->cycle_frequency_ * this->simulate_ahead_time_);
    for (int cycle = 1; cycle <= max_cycles; ++cycle) {
      const double change = speed * (cycle / this->cycle_frequency_);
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
        why = std::string("newly covered lethal or unknown cell ") + (Direction < 0 ? "behind" : "ahead") +
          " (cost " + std::to_string(static_cast<int>(cost)) + " at " + std::to_string(wx) + ", " +
          std::to_string(wy) + "; rover " + std::to_string(now.x) + ", " + std::to_string(now.y) + ")";
        return false;
      }
    }
    return true;
  }

  // EXP_NAV_080: prefer_forward (escape_check.hpp) at the start pose over the commanded distance.
  bool forwardOpensSpace(std::string & why)
  {
    std::shared_ptr<nav2_costmap_2d::Costmap2D> costmap;
    try {
      costmap = costmap_sub_->getCostmap();
    } catch (const std::exception &) {
      return false;  // no costmap: back up as before (escapeFree refuses then)
    }
    std::vector<geometry_msgs::msg::Point> footprint;
    std_msgs::msg::Header header;
    if (!footprint_sub_->getFootprintInRobotFrame(footprint, header)) {
      return false;
    }
    const double distance = std::fabs(this->command_x_);
    if (!prefer_forward(*costmap, footprint, start_, distance, kClearanceRadiusM, kClearanceMarginM)) {
      return false;
    }
    const double ahead = lethal_clearance(*costmap, footprint, moved_straight(start_, distance, 1), kClearanceRadiusM);
    const double behind = lethal_clearance(*costmap, footprint, moved_straight(start_, distance, -1), kClearanceRadiusM);
    why = "backing " + std::to_string(distance) + " m leaves " + std::to_string(behind) +
      " m to the nearest lethal cell, forwards " + (std::isinf(ahead) ? std::string("none") : std::to_string(ahead)) +
      " m (rover " + std::to_string(start_.x) + ", " + std::to_string(start_.y) + ")";
    return true;
  }

  Pose2 start_{0.0, 0.0, 0.0};
  bool skip_{false};
  int max_repeats_{0};
  bool no_progress_{false};
  std::unique_ptr<nav2_costmap_2d::CostmapSubscriber> costmap_sub_;
  std::unique_ptr<nav2_costmap_2d::FootprintSubscriber> footprint_sub_;
};

class EscapeBackUp : public EscapeDrive<BackUpAction, -1> {};
class EscapeDriveOnHeading : public EscapeDrive<DriveOnHeadingAction, 1> {};

}  // namespace rover_navigation

PLUGINLIB_EXPORT_CLASS(rover_navigation::EscapeBackUp, nav2_core::Behavior)
PLUGINLIB_EXPORT_CLASS(rover_navigation::EscapeDriveOnHeading, nav2_core::Behavior)
