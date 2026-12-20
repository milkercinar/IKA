// rover_navigation::MapFrameProgressChecker (EXP_TERRAIN_NAT_005 candidate): loaded through pluginlib as
// controller_server does; progress is judged on the map-frame pose.

#include <gtest/gtest.h>

#include <chrono>
#include <memory>
#include <string>
#include <thread>

#include "geometry_msgs/msg/pose_stamped.hpp"
#include "geometry_msgs/msg/transform_stamped.hpp"
#include "nav2_core/progress_checker.hpp"
#include "pluginlib/class_loader.hpp"
#include "rclcpp/rclcpp.hpp"
#include "rclcpp_lifecycle/lifecycle_node.hpp"
#include "tf2_ros/static_transform_broadcaster.h"

namespace
{

geometry_msgs::msg::PoseStamped odom_pose(double x)
{
  geometry_msgs::msg::PoseStamped p;
  p.header.frame_id = "odom";
  p.pose.position.x = x;
  p.pose.orientation.w = 1.0;
  return p;
}

class Fixture : public ::testing::Test
{
protected:
  void SetUp() override
  {
    rclcpp::NodeOptions options;
    options.parameter_overrides(
      {{"pc.required_movement_radius", 0.3}, {"pc.required_movement_angle", 0.3},
        {"pc.movement_time_allowance", 1.0}});
    node_ = std::make_shared<rclcpp_lifecycle::LifecycleNode>("progress_test", options);
    tf_node_ = std::make_shared<rclcpp::Node>("progress_test_tf");
    broadcaster_ = std::make_shared<tf2_ros::StaticTransformBroadcaster>(tf_node_);
    set_map_to_odom(0.0);
    checker_ = loader_.createSharedInstance("rover_navigation::MapFrameProgressChecker");
    checker_->initialize(node_, "pc");
    std::this_thread::sleep_for(std::chrono::milliseconds(500));  // the listener's thread receives /tf_static
  }

  void set_map_to_odom(double x)
  {
    geometry_msgs::msg::TransformStamped t;
    t.header.stamp = tf_node_->now();
    t.header.frame_id = "map";
    t.child_frame_id = "odom";
    t.transform.translation.x = x;
    t.transform.rotation.w = 1.0;
    broadcaster_->sendTransform(t);
    std::this_thread::sleep_for(std::chrono::milliseconds(200));
  }

  pluginlib::ClassLoader<nav2_core::ProgressChecker> loader_{"nav2_core", "nav2_core::ProgressChecker"};
  rclcpp_lifecycle::LifecycleNode::SharedPtr node_;
  rclcpp::Node::SharedPtr tf_node_;
  std::shared_ptr<tf2_ros::StaticTransformBroadcaster> broadcaster_;
  std::shared_ptr<nav2_core::ProgressChecker> checker_;
};

TEST_F(Fixture, TrackSlipIsNoProgress)
{
  // odom runs ahead with the tracks while map -> odom pulls it back: the map pose stays at 0
  auto pose = odom_pose(0.0);
  EXPECT_TRUE(checker_->check(pose));
  bool progressed = true;
  for (int i = 1; i <= 10; ++i) {
    set_map_to_odom(-0.2 * i);
    pose = odom_pose(0.2 * i);
    progressed = checker_->check(pose);
  }
  EXPECT_FALSE(progressed);
}

TEST_F(Fixture, RealMotionIsProgress)
{
  auto pose = odom_pose(0.0);
  EXPECT_TRUE(checker_->check(pose));
  for (int i = 1; i <= 8; ++i) {
    pose = odom_pose(0.2 * i);
    std::this_thread::sleep_for(std::chrono::milliseconds(200));
    EXPECT_TRUE(checker_->check(pose));
  }
}

TEST_F(Fixture, StandingStillIsNoProgress)
{
  auto pose = odom_pose(0.0);
  EXPECT_TRUE(checker_->check(pose));
  std::this_thread::sleep_for(std::chrono::milliseconds(1300));
  EXPECT_FALSE(checker_->check(pose));
}

}  // namespace

int main(int argc, char ** argv)
{
  ::testing::InitGoogleTest(&argc, argv);
  rclcpp::init(argc, argv);
  const int result = RUN_ALL_TESTS();
  rclcpp::shutdown();
  return result;
}
