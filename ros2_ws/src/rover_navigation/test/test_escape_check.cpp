// Escape collision check (ADR 2026-12-10 "Sıkışmadan kaçış: EscapeBackUp").
#include <gtest/gtest.h>

#include <vector>

#include "rover_navigation/escape_check.hpp"

using nav2_costmap_2d::Costmap2D;
using nav2_costmap_2d::FREE_SPACE;
using nav2_costmap_2d::LETHAL_OBSTACLE;
using nav2_costmap_2d::NO_INFORMATION;
using rover_navigation::newly_covered_free;
using rover_navigation::Pose2;

namespace
{

geometry_msgs::msg::Point pt(double x, double y)
{
  geometry_msgs::msg::Point p;
  p.x = x;
  p.y = y;
  return p;
}

// The local costmap footprint of nav2_simulation.yaml (base frame, padded rectangle with a nose).
std::vector<geometry_msgs::msg::Point> footprint()
{
  return {pt(0.85, 0.2), pt(0.85, -0.2), pt(0.65, -0.386), pt(-0.65, -0.386), pt(-0.65, 0.386), pt(0.65, 0.386)};
}

// 6 x 6 m, 0.05 m, origin (-3, -3): the rover stands at the origin facing +x.
Costmap2D free_map()
{
  return Costmap2D(120, 120, 0.05, -3.0, -3.0, FREE_SPACE);
}

void set_world(Costmap2D & map, double x, double y, unsigned char cost)
{
  unsigned int mx, my;
  ASSERT_TRUE(map.worldToMap(x, y, mx, my));
  map.setCost(mx, my, cost);
}

const Pose2 kStart{0.0, 0.0, 0.0};

}  // namespace

TEST(EscapeCheck, BackingAwayFromALethalCellUnderTheNoseIsFree)
{
  auto map = free_map();
  set_world(map, 0.82, 0.0, LETHAL_OBSTACLE);   // under the nose: Nav2's BackUp refuses at the standing pose
  set_world(map, 0.40, 0.30, LETHAL_OBSTACLE);  // under the hull side
  EXPECT_TRUE(newly_covered_free(map, footprint(), kStart, Pose2{-0.10, 0.0, 0.0}));
  EXPECT_TRUE(newly_covered_free(map, footprint(), kStart, Pose2{-0.30, 0.0, 0.0}));
}

TEST(EscapeCheck, ALethalCellBehindTheRoverBlocks)
{
  auto map = free_map();
  set_world(map, -0.80, 0.0, LETHAL_OBSTACLE);  // 0.15 m behind the rear edge
  EXPECT_TRUE(newly_covered_free(map, footprint(), kStart, Pose2{-0.10, 0.0, 0.0}));
  EXPECT_FALSE(newly_covered_free(map, footprint(), kStart, Pose2{-0.20, 0.0, 0.0}));
}

TEST(EscapeCheck, UnknownCellsBehindBlockLikeNav2)
{
  auto map = free_map();
  set_world(map, -0.75, 0.30, NO_INFORMATION);
  EXPECT_FALSE(newly_covered_free(map, footprint(), kStart, Pose2{-0.20, 0.0, 0.0}));
}

TEST(EscapeCheck, ACellThatTurnsLethalUnderTheStartFootprintStaysCovered)
{
  // The start footprint is geometry, not the cells that were lethal at the start: a cell flipping to lethal
  // under the body while backing out does not stop the escape.
  auto map = free_map();
  EXPECT_TRUE(newly_covered_free(map, footprint(), kStart, Pose2{-0.10, 0.0, 0.0}));
  set_world(map, 0.0, 0.0, LETHAL_OBSTACLE);
  EXPECT_TRUE(newly_covered_free(map, footprint(), kStart, Pose2{-0.20, 0.0, 0.0}));
}

TEST(EscapeCheck, TurningOrSlidingSidewaysOntoALethalCellBlocks)
{
  auto map = free_map();
  set_world(map, 0.0, 0.50, LETHAL_OBSTACLE);  // 0.11 m beside the hull
  EXPECT_FALSE(newly_covered_free(map, footprint(), kStart, Pose2{0.0, 0.15, 0.0}));
  set_world(map, -0.50, -0.54, LETHAL_OBSTACLE);  // where the rear right corner swings to
  EXPECT_FALSE(newly_covered_free(map, footprint(), kStart, Pose2{0.0, 0.0, 0.3}));
}

TEST(EscapeCheck, LeavingTheCostmapIsNotFree)
{
  auto map = free_map();
  EXPECT_FALSE(newly_covered_free(map, footprint(), kStart, Pose2{-2.5, 0.0, 0.0}));
}

TEST(EscapeCheck, ForwardEscapeOffAWallFootBehindIsFree)
{
  // EXP_NAV_077 (DECISIONS 2026-12-20 "İleri kaçış"): tail at a wall foot, nothing ahead. Backing newly covers the
  // wall and is refused; driving forwards off it only leaves cells and is free.
  auto map = free_map();
  for (double y = -0.6; y <= 0.6; y += 0.05) {
    set_world(map, -0.80, y, LETHAL_OBSTACLE);  // wall foot 0.15 m behind the rear edge
  }
  EXPECT_FALSE(newly_covered_free(map, footprint(), kStart, Pose2{-0.20, 0.0, 0.0}));
  EXPECT_TRUE(newly_covered_free(map, footprint(), kStart, Pose2{0.30, 0.0, 0.0}));
}

TEST(EscapeCheck, ForwardEscapeStopsAtALethalOrUnknownCellAhead)
{
  auto map = free_map();
  set_world(map, 1.05, 0.0, LETHAL_OBSTACLE);  // 0.2 m ahead of the nose
  EXPECT_TRUE(newly_covered_free(map, footprint(), kStart, Pose2{0.10, 0.0, 0.0}));
  EXPECT_FALSE(newly_covered_free(map, footprint(), kStart, Pose2{0.30, 0.0, 0.0}));
  auto unknown = free_map();
  set_world(unknown, 0.95, 0.30, NO_INFORMATION);
  EXPECT_FALSE(newly_covered_free(unknown, footprint(), kStart, Pose2{0.30, 0.0, 0.0}));
}

TEST(EscapeCheck, NoRepeatWithoutProgress)
{
  // EXP_NAV_078: the previous escape ended at the ditch edge stand-off; nothing moved since -> not repeated.
  using rover_navigation::repeat_without_progress;
  const Pose2 end{7.65, 0.0, 0.0};
  EXPECT_TRUE(repeat_without_progress(end, 17.0, Pose2{7.66, 0.01, 0.02}, 120.0, 0.10, 0.26));
  // Progress in between: drove 0.3 m, or turned in place 30 deg (slopes corridor after the forward escape).
  EXPECT_FALSE(repeat_without_progress(end, 17.0, Pose2{7.95, 0.0, 0.0}, 120.0, 0.10, 0.26));
  EXPECT_FALSE(repeat_without_progress(end, 17.0, Pose2{7.65, 0.0, 0.52}, 120.0, 0.10, 0.26));
  EXPECT_FALSE(repeat_without_progress(end, 17.0, Pose2{7.65, 0.0, -0.52}, 120.0, 0.10, 0.26));
  // Yaw wraps: +179 deg vs -179 deg is a 2 deg turn.
  EXPECT_TRUE(repeat_without_progress(Pose2{0.0, 0.0, 3.12}, 5.0, Pose2{0.0, 0.0, -3.12}, 120.0, 0.10, 0.26));
  // Outside the window (or a clock jump backwards): allowed again.
  EXPECT_FALSE(repeat_without_progress(end, 121.0, end, 120.0, 0.10, 0.26));
  EXPECT_FALSE(repeat_without_progress(end, -1.0, end, 120.0, 0.10, 0.26));
}
