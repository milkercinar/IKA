// Escape collision check (ADR 2026-12-10 "Sıkışmadan kaçış: EscapeBackUp", Oğuzhan 2026-12-10: "onay veriyorum
// hepsine, senin önerilerinle devam edelim").
//
// Nav2 Humble BackUp (DriveOnHeading) checks the padded footprint at every simulated pose, the current pose
// first. When /mapping/traversability turns cells under the rover's nose lethal after it stopped (pit rim pulled
// to the pit wall, 30 deg foot slope smoothing, platform edge; EXP_NAV_040/044 layer dumps), the current pose
// already "collides" and backing away is refused at once, although it only moves the body off those cells.
//
// This check asks what the motion newly covers instead: a pose is free when no lethal or unknown local-costmap
// cell lies under the footprint there except cells the footprint already covered at the escape's start pose.
// The same rule as rover_vehicle's map gate (swept area minus today's footprint), at the local costmap's
// resolution. Cells the rover already covers cannot get worse by moving straight back off them; everything the
// body newly reaches must be free. rover_vehicle's reverse map gate on /mapping/traversability stays in force.

#pragma once

#include <algorithm>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <limits>
#include <unordered_set>
#include <vector>

#include "geometry_msgs/msg/point.hpp"
#include "nav2_costmap_2d/cost_values.hpp"
#include "nav2_costmap_2d/costmap_2d.hpp"

namespace rover_navigation
{

struct Pose2
{
  double x;
  double y;
  double yaw;
};

// Cells (index = my * size_x + mx) under the footprint (base frame points) at pose; false if any vertex lies
// outside the costmap.
inline bool footprint_cells(
  nav2_costmap_2d::Costmap2D & costmap, const std::vector<geometry_msgs::msg::Point> & footprint,
  const Pose2 & pose, std::vector<nav2_costmap_2d::MapLocation> & cells)
{
  cells.clear();
  if (footprint.size() < 3) {
    return false;
  }
  const double c = std::cos(pose.yaw), s = std::sin(pose.yaw);
  std::vector<nav2_costmap_2d::MapLocation> polygon;
  polygon.reserve(footprint.size());
  for (const auto & p : footprint) {
    unsigned int mx, my;
    if (!costmap.worldToMap(pose.x + c * p.x - s * p.y, pose.y + s * p.x + c * p.y, mx, my)) {
      return false;
    }
    polygon.push_back({mx, my});
  }
  costmap.convexFillCells(polygon, cells);
  return true;
}

// Footprint vertices (base frame) placed at pose, in the costmap frame.
inline std::vector<geometry_msgs::msg::Point> footprint_at(
  const std::vector<geometry_msgs::msg::Point> & footprint, const Pose2 & pose)
{
  const double c = std::cos(pose.yaw), s = std::sin(pose.yaw);
  std::vector<geometry_msgs::msg::Point> out;
  out.reserve(footprint.size());
  for (const auto & p : footprint) {
    geometry_msgs::msg::Point q;
    q.x = pose.x + c * p.x - s * p.y;
    q.y = pose.y + s * p.x + c * p.y;
    out.push_back(q);
  }
  return out;
}

// True when (x, y) lies inside or on the convex polygon (either winding).
inline bool inside_convex(const std::vector<geometry_msgs::msg::Point> & polygon, double x, double y)
{
  bool positive = false, negative = false;
  for (std::size_t i = 0; i < polygon.size(); ++i) {
    const auto & a = polygon[i];
    const auto & b = polygon[(i + 1) % polygon.size()];
    const double cross = (b.x - a.x) * (y - a.y) - (b.y - a.y) * (x - a.x);
    positive = positive || cross > 0.0;
    negative = negative || cross < 0.0;
    if (positive && negative) {
      return false;
    }
  }
  return true;
}

// EXP_NAV_079 (DECISIONS 2026-12-20 "İleri Kaçış", 2026-12-21 second addendum): a newly rasterised cell blocks
// only when its centre lies inside the footprint polygon at that pose. The raster of a slanted side edge moves by a
// cell with millimetres of travel, so a lethal cell 2-3 cm beside the hull (outside the padded footprint, never
// entered by a straight escape) refused both escapes (EXP_NAV_078 slopes 3: the 25 deg descent, 9 refusals in a
// row; probe: 6% of side-band cells blocked both ways). The body reaches a blocking cell's centre at most half a
// cell (2.5 cm at 0.05 m) later than its edge, inside the 0.10 m footprint padding.
//
// True when moving from `start` to `pose` newly covers no cell at or above `blocking_cost` (default: lethal and
// unknown, as Nav2's own collision check). A footprint leaving the costmap is not free.
inline bool newly_covered_free(
  nav2_costmap_2d::Costmap2D & costmap, const std::vector<geometry_msgs::msg::Point> & footprint,
  const Pose2 & start, const Pose2 & pose,
  unsigned char blocking_cost = nav2_costmap_2d::LETHAL_OBSTACLE,
  nav2_costmap_2d::MapLocation * blocked = nullptr, unsigned char * blocked_cost = nullptr)
{
  std::vector<nav2_costmap_2d::MapLocation> start_cells, cells;
  if (!footprint_cells(costmap, footprint, start, start_cells) ||
    !footprint_cells(costmap, footprint, pose, cells))
  {
    return false;
  }
  const auto polygon = footprint_at(footprint, pose);
  const unsigned int size_x = costmap.getSizeInCellsX();
  std::unordered_set<std::uint64_t> covered;
  covered.reserve(start_cells.size() * 2);
  for (const auto & cell : start_cells) {
    covered.insert(static_cast<std::uint64_t>(cell.y) * size_x + cell.x);
  }
  for (const auto & cell : cells) {
    if (covered.count(static_cast<std::uint64_t>(cell.y) * size_x + cell.x)) {
      continue;
    }
    if (costmap.getCost(cell.x, cell.y) >= blocking_cost) {
      double wx = 0.0, wy = 0.0;
      costmap.mapToWorld(cell.x, cell.y, wx, wy);
      if (!inside_convex(polygon, wx, wy)) {
        continue;  // grazed by the raster, not entered
      }
      if (blocked) {*blocked = cell;}
      if (blocked_cost) {*blocked_cost = costmap.getCost(cell.x, cell.y);}
      return false;
    }
  }
  return true;
}

// EXP_NAV_078 (DECISIONS 2026-12-20 "İleri Kaçış" eki): an escape is not repeated while the rover has made no
// progress since the previous one ended. True when an escape that ended at `last_end` `age_s` ago (within
// `window_s`) left the rover where it still stands: moved less than `min_move_m` and turned less than
// `min_turn_rad`. EXP_NAV_077 ditch 2 and 3: the goal beyond the ditch had no path at all, so every recovery round
// backed up another 0.3 m from the edge (7.95 -> 7.37 m) without anything else happening in between.
inline bool repeat_without_progress(
  const Pose2 & last_end, double age_s, const Pose2 & now, double window_s, double min_move_m,
  double min_turn_rad)
{
  if (age_s < 0.0 || age_s > window_s) {
    return false;
  }
  const double moved = std::hypot(now.x - last_end.x, now.y - last_end.y);
  const double turned = std::fabs(std::remainder(now.yaw - last_end.yaw, 2.0 * M_PI));
  return moved < min_move_m && turned < min_turn_rad;
}

// EXP_NAV_081 candidate (TASARIM_SIKISMA_2027-01.md): may an escape instance move although the rover made no
// progress since the last escape? `repeats` counts the escapes made in a row without progress. With `max_repeats` 0
// (the default, every instance before EXP_NAV_081) nothing changes: no repeat without progress. The operator tree
// uses instances with max_repeats > 0 only while the planner has a full path to the goal, so the rover backs off
// again when the path exists but cannot be driven (a turn cut by the turning-sweep gate: slopes 8, ramp P4, demo
// rehearsal r5), not when there is no path at all (EXP_NAV_077 ditch: nearest reachable point).
inline bool repeat_allowed(bool no_progress, int repeats, int max_repeats)
{
  return !no_progress || repeats < max_repeats;
}

// The count after an escape that actually starts moving: one more without progress, or 0 after progress.
inline int count_escape(bool no_progress, int repeats)
{
  return no_progress ? repeats + 1 : 0;
}

// Distance from (x, y) to the convex polygon; 0 inside or on it.
inline double polygon_distance(const std::vector<geometry_msgs::msg::Point> & polygon, double x, double y)
{
  if (inside_convex(polygon, x, y)) {
    return 0.0;
  }
  double best = std::numeric_limits<double>::infinity();
  for (std::size_t i = 0; i < polygon.size(); ++i) {
    const auto & a = polygon[i];
    const auto & b = polygon[(i + 1) % polygon.size()];
    const double ex = b.x - a.x, ey = b.y - a.y;
    const double length2 = ex * ex + ey * ey;
    const double t = length2 > 0.0 ? std::clamp(((x - a.x) * ex + (y - a.y) * ey) / length2, 0.0, 1.0) : 0.0;
    best = std::min(best, std::hypot(x - (a.x + t * ex), y - (a.y + t * ey)));
  }
  return best;
}

// Smallest distance between the footprint at `pose` and the centre of a lethal cell (LETHAL_OBSTACLE only; unknown
// cells are not obstacles here) within `radius` of the pose; infinity when there is none.
inline double lethal_clearance(
  nav2_costmap_2d::Costmap2D & costmap, const std::vector<geometry_msgs::msg::Point> & footprint,
  const Pose2 & pose, double radius)
{
  const auto polygon = footprint_at(footprint, pose);
  int x0 = 0, y0 = 0, x1 = 0, y1 = 0;
  costmap.worldToMapEnforceBounds(pose.x - radius, pose.y - radius, x0, y0);
  costmap.worldToMapEnforceBounds(pose.x + radius, pose.y + radius, x1, y1);
  double best = std::numeric_limits<double>::infinity();
  for (int my = y0; my <= y1; ++my) {
    for (int mx = x0; mx <= x1; ++mx) {
      if (costmap.getCost(mx, my) != nav2_costmap_2d::LETHAL_OBSTACLE) {
        continue;
      }
      double wx = 0.0, wy = 0.0;
      costmap.mapToWorld(mx, my, wx, wy);
      if (std::hypot(wx - pose.x, wy - pose.y) > radius) {
        continue;
      }
      best = std::min(best, polygon_distance(polygon, wx, wy));
    }
  }
  return best;
}

// The pose `distance` metres straight ahead (direction +1) or back (-1) of `start`.
inline Pose2 moved_straight(const Pose2 & start, double distance, int direction)
{
  const double d = direction * std::fabs(distance);
  return {start.x + d * std::cos(start.yaw), start.y + d * std::sin(start.yaw), start.yaw};
}

// EXP_NAV_080 (DECISIONS 2026-12-20 "İleri Kaçış", 2026-12-22 third addendum): an escape moves the way that opens
// space. True when driving `distance` forwards newly covers nothing blocking (newly_covered_free every `step`) and
// leaves the footprint more than `margin` farther from the nearest lethal cell (within `radius`) than backing the
// same distance would. EXP_RELEASE_012 slopes 1: in the 3 m corridor between the 30 and 35 deg platforms, the
// 30 deg platform's edge behind one side, each 0.3 m back-up took the tail nearer that edge (rover 23.12, 15.73 ->
// 23.85, 14.84 world), the in-place turn stayed blocked by the turning-sweep gate and the goal at the ramp foot was
// given up. A rover facing a pit or ditch edge still backs away.
inline bool prefer_forward(
  nav2_costmap_2d::Costmap2D & costmap, const std::vector<geometry_msgs::msg::Point> & footprint,
  const Pose2 & start, double distance, double radius, double margin, double step = 0.05)
{
  const int steps = std::max(1, static_cast<int>(std::ceil(std::fabs(distance) / step)));
  for (int k = 1; k <= steps; ++k) {
    if (!newly_covered_free(costmap, footprint, start, moved_straight(start, distance * k / steps, 1))) {
      return false;
    }
  }
  const double forward = lethal_clearance(costmap, footprint, moved_straight(start, distance, 1), radius);
  const double backward = lethal_clearance(costmap, footprint, moved_straight(start, distance, -1), radius);
  if (std::isinf(forward) && std::isinf(backward)) {
    return false;
  }
  return forward > backward + margin;
}

}  // namespace rover_navigation
