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

// EXP_NAV_081 candidate: a bounded number of escapes without progress, reset by progress.
TEST(EscapeCheck, RepeatAllowedIsBoundedAndResetByProgress)
{
  using rover_navigation::count_escape;
  using rover_navigation::repeat_allowed;
  // Default instance (max 0): as EXP_NAV_078, never a repeat without progress; progress always allowed.
  EXPECT_FALSE(repeat_allowed(true, 0, 0));
  EXPECT_TRUE(repeat_allowed(false, 0, 0));
  EXPECT_TRUE(repeat_allowed(false, 5, 0));
  // Full-path instance (max 2): two escapes without progress after the first one, then refused.
  int repeats = count_escape(false, 7);
  EXPECT_EQ(repeats, 0);
  EXPECT_TRUE(repeat_allowed(true, repeats, 2));
  repeats = count_escape(true, repeats);
  EXPECT_TRUE(repeat_allowed(true, repeats, 2));
  repeats = count_escape(true, repeats);
  EXPECT_EQ(repeats, 2);
  EXPECT_FALSE(repeat_allowed(true, repeats, 2));
  // The rover made progress: allowed, and the count starts again.
  EXPECT_TRUE(repeat_allowed(false, repeats, 2));
  EXPECT_EQ(count_escape(false, repeats), 0);
}

// EXP_NAV_079: the padded footprint of the local costmap (published_footprint, padding 0.10 m).
std::vector<geometry_msgs::msg::Point> padded_footprint()
{
  return {pt(0.95, 0.3), pt(0.95, -0.3), pt(0.75, -0.486), pt(-0.75, -0.486), pt(-0.75, 0.486), pt(0.75, 0.486)};
}

bool straight_free(Costmap2D & map, const Pose2 & start, double distance)
{
  for (int c = 1; c <= 5; ++c) {
    const double d = distance * c / 5.0;
    if (!newly_covered_free(
        map, padded_footprint(), start,
        Pose2{start.x + d * std::cos(start.yaw), start.y + d * std::sin(start.yaw), start.yaw}))
    {
      return false;
    }
  }
  return true;
}

TEST(EscapeCheck, ACellGrazingTheSideBlocksNeitherDirection)
{
  // EXP_NAV_078 slopes 3: a lethal cell 3 cm beside the hull refused the backward and the forward escape.
  const double yaw = 7.0 * M_PI / 180.0;
  const Pose2 start{0.0, 0.0, yaw};
  auto map = free_map();
  const double bx = 0.089, by = 0.518;  // outside the padded half width 0.486
  set_world(map, bx * std::cos(yaw) - by * std::sin(yaw), bx * std::sin(yaw) + by * std::cos(yaw), LETHAL_OBSTACLE);
  EXPECT_TRUE(straight_free(map, start, 0.10));
  EXPECT_TRUE(straight_free(map, start, -0.10));
}

TEST(EscapeCheck, NoSideBandCellBlocksBothDirections)
{
  auto map = free_map();
  int both = 0, total = 0;
  for (int yd = 0; yd < 180; yd += 13) {
    const double yaw = yd * M_PI / 180.0;
    const Pose2 start{0.0, 0.0, yaw};
    for (int i = -20; i <= 20; ++i) {
      for (int j = -20; j <= 20; ++j) {
        const double cx = -3.0 + (60 + i + 0.5) * 0.05, cy = -3.0 + (60 + j + 0.5) * 0.05;
        const double bx = cx * std::cos(yaw) + cy * std::sin(yaw);
        const double by = -cx * std::sin(yaw) + cy * std::cos(yaw);
        if (std::fabs(by) < 0.49 || std::fabs(by) > 0.6 || std::fabs(bx) > 0.7) {continue;}
        map.setCost(60 + i, 60 + j, LETHAL_OBSTACLE);
        const bool fwd = straight_free(map, start, 0.10), back = straight_free(map, start, -0.10);
        map.setCost(60 + i, 60 + j, FREE_SPACE);
        ++total;
        both += (!fwd && !back) ? 1 : 0;
      }
    }
  }
  EXPECT_GT(total, 1000);
  EXPECT_EQ(both, 0);
}

TEST(EscapeCheck, AnEnteredCellStillBlocks)
{
  // The cell centre 4 cm behind the padded rear edge: reached within 0.10 m of backing, free forwards.
  auto map = free_map();
  set_world(map, -0.79, 0.0, LETHAL_OBSTACLE);
  EXPECT_FALSE(straight_free(map, kStart, -0.10));
  EXPECT_TRUE(straight_free(map, kStart, 0.10));
}

// EXP_NAV_080: escape direction. A row of lethal cells along world y = wall_y (x from -3 to 3).
void wall_row(Costmap2D & map, double wall_y, unsigned char cost = LETHAL_OBSTACLE)
{
  for (double x = -2.975; x < 3.0; x += 0.05) {
    set_world(map, x, wall_y, cost);
  }
}

using rover_navigation::lethal_clearance;
using rover_navigation::prefer_forward;

TEST(EscapeDirection, CorridorEdgeBehindOneSideDrivesForwards)
{
  // EXP_RELEASE_012 slopes 1: facing 130 deg (nose away from the edge), the platform edge 1.2 m south of the
  // centre. Backing 0.3 m is allowed but takes the tail to 0.11 m from the edge; forwards leaves 0.57 m.
  const Pose2 start{0.0, 0.0, 130.0 * M_PI / 180.0};
  auto map = free_map();
  wall_row(map, -1.225);
  EXPECT_TRUE(straight_free(map, start, -0.3));
  const double back = lethal_clearance(map, padded_footprint(), rover_navigation::moved_straight(start, 0.3, -1), 1.5);
  const double fwd = lethal_clearance(map, padded_footprint(), rover_navigation::moved_straight(start, 0.3, 1), 1.5);
  EXPECT_LT(back, fwd);
  EXPECT_TRUE(prefer_forward(map, padded_footprint(), start, 0.3, 1.5, 0.05));
}

TEST(EscapeDirection, PitEdgeAheadStillBacksAway)
{
  // EXP_NAV_067 ditch / hazard approach: the edge 0.25 m ahead of the padded nose.
  auto map = free_map();
  for (double y = -0.975; y < 1.0; y += 0.05) {
    set_world(map, 1.225, y, LETHAL_OBSTACLE);
  }
  EXPECT_FALSE(prefer_forward(map, padded_footprint(), kStart, 0.3, 1.5, 0.05));
}

TEST(EscapeDirection, AnObstacleAheadOutOfReachStillBacksAway)
{
  // Forwards is free (0.6 m ahead of the nose) but ends nearer the obstacle than backing.
  auto map = free_map();
  set_world(map, 1.575, 0.0, LETHAL_OBSTACLE);
  EXPECT_FALSE(prefer_forward(map, padded_footprint(), kStart, 0.3, 1.5, 0.05));
}

TEST(EscapeDirection, OpenGroundBacksUpAsBefore)
{
  auto map = free_map();
  EXPECT_FALSE(prefer_forward(map, padded_footprint(), kStart, 0.3, 1.5, 0.05));
}

TEST(EscapeDirection, UnknownGroundAheadKeepsTheBackUp)
{
  // The wall behind would favour forwards, but forwards newly covers unobserved ground.
  const Pose2 start{0.0, 0.0, 130.0 * M_PI / 180.0};
  auto map = free_map();
  wall_row(map, -1.225);
  for (double y = -0.5; y < 1.5; y += 0.05) {
    for (double x = -1.5; x < 0.5; x += 0.05) {
      const double bx = x * std::cos(start.yaw) + y * std::sin(start.yaw);
      if (bx > 1.0 && bx < 1.3) {
        set_world(map, x, y, NO_INFORMATION);
      }
    }
  }
  EXPECT_FALSE(prefer_forward(map, padded_footprint(), start, 0.3, 1.5, 0.05));
}

TEST(EscapeDirection, SmallGainIsNoReason)
{
  // A wall exactly beside the rover (parallel): both directions keep the same clearance.
  auto map = free_map();
  wall_row(map, -0.725);
  EXPECT_FALSE(prefer_forward(map, padded_footprint(), kStart, 0.3, 1.5, 0.05));
}

TEST(EscapeDirection, PolygonDistance)
{
  const auto poly = padded_footprint();
  EXPECT_DOUBLE_EQ(rover_navigation::polygon_distance(poly, 0.0, 0.0), 0.0);
  EXPECT_NEAR(rover_navigation::polygon_distance(poly, -1.0, 0.0), 0.25, 1e-9);
  EXPECT_NEAR(rover_navigation::polygon_distance(poly, 0.0, 0.686), 0.2, 1e-9);
}
