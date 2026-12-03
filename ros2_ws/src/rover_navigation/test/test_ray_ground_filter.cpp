// EXP_TERRAIN_005: the near-field ground filter drops a climbable ramp face from the scan slice and keeps
// anything standing on the ground (synthetic base_link clouds; ground under the rover at z = -0.12).

#include <gtest/gtest.h>

#include <cmath>
#include <functional>
#include <random>
#include <vector>

#include "rover_navigation/ray_ground_filter.hpp"

using rover_navigation::RayGroundFilter;
using rover_navigation::RayGroundParams;

namespace
{
constexpr double kBase = 0.12;
constexpr double kSliceMin = 0.03;  // scan_projection.yaml min_height (base_link)
constexpr double kTrackFront = 0.65;

double ramp(double x, double deg)
{
  return -kBase + std::max(0.0, x - kTrackFront) * std::tan(deg * M_PI / 180.0);
}

// Surface samples ahead of the rover with the simulated LiDAR's 1 cm noise (fixed seed), plus extra points.
std::vector<float> surface(const std::function<double(double)> & height, unsigned seed = 7, double noise = 0.01)
{
  std::mt19937 rng(seed);
  std::normal_distribution<double> n(0.0, noise);
  std::vector<float> xyz;
  for (double x = 0.7; x < 4.0; x += 0.02) {
    for (double y = -0.6; y <= 0.6; y += 0.03) {
      xyz.insert(xyz.end(), {static_cast<float>(x), static_cast<float>(y), static_cast<float>(height(x) + n(rng))});
    }
  }
  return xyz;
}

// Points of xyz inside the slice band within [min_x, max_x] ahead and |y| <= half_width that survive the filter.
int kept_in_slice(
  const std::vector<float> & xyz, const std::vector<bool> & drop, double min_x, double max_x,
  double half_width = 0.6)
{
  int kept = 0;
  for (std::size_t i = 0; i < drop.size(); ++i) {
    const double x = xyz[3 * i], y = xyz[3 * i + 1], z = xyz[3 * i + 2];
    kept += !drop[i] && x >= min_x && x <= max_x && std::abs(y) <= half_width && z >= kSliceMin && z <= 0.88;
  }
  return kept;
}

void add_box(std::vector<float> & xyz, double x0, double x1, double base_z, double height)
{
  for (double x = x0; x <= x1; x += 0.02) {
    for (double y = -0.2; y <= 0.2; y += 0.05) {
      for (double z = base_z; z <= base_z + height; z += 0.02) {
        xyz.insert(xyz.end(), {static_cast<float>(x), static_cast<float>(y), static_cast<float>(z)});
      }
    }
  }
}
}  // namespace

TEST(RayGroundFilter, Ramp25IsGroundInTheSlice)
{
  const RayGroundFilter filter{RayGroundParams{}};
  for (unsigned seed = 1; seed <= 5; ++seed) {
    for (double deg : {10.0, 15.0, 20.0, 25.0}) {
      const auto xyz = surface([deg](double x) {return ramp(x, deg);}, seed);
      const auto drop = filter.classify(xyz);
      // the rover's corridor (the sampled patch's clipped edge sectors at |y| 0.6 are left out)
      EXPECT_EQ(kept_in_slice(xyz, drop, 0.0, 3.0, 0.5), 0) << deg << " deg ramp face left, seed " << seed;
      // rover_vehicle front stop zone (x <= 1.0, |y| <= 0.486) fires at 3 points: never on a climbable face
      EXPECT_LT(kept_in_slice(xyz, drop, 0.0, 1.0, 0.486), 3) << deg << " deg ramp in the stop zone, seed " << seed;
    }
  }
}

TEST(RayGroundFilter, Ramp30StaysInTheSlice)
{
  const RayGroundFilter filter{RayGroundParams{}};
  for (double deg : {31.0, 35.0, 45.0}) {
    const auto xyz = surface([deg](double x) {return ramp(x, deg);});
    EXPECT_GT(kept_in_slice(xyz, filter.classify(xyz), 0.0, 1.5), 0) << deg << " deg face removed";
  }
}

TEST(RayGroundFilter, ObstaclesOnFlatGroundAndOnTheRampStay)
{
  const RayGroundFilter filter{RayGroundParams{}};
  auto flat = surface([](double) {return -kBase;});
  add_box(flat, 1.2, 1.4, -kBase, 0.3);  // 30 cm box 1.2 m ahead
  EXPECT_GT(kept_in_slice(flat, filter.classify(flat), 1.15, 1.45), 50);

  auto ramped = surface([](double x) {return ramp(x, 25.0);});
  add_box(ramped, 1.6, 1.8, ramp(1.6, 25.0), 0.3);  // box standing on the 25 deg ramp
  EXPECT_GT(kept_in_slice(ramped, filter.classify(ramped), 1.55, 1.85), 50);

  auto wall = surface([](double) {return -kBase;});
  add_box(wall, 1.5, 1.52, -kBase, 0.8);  // thin wall
  EXPECT_GT(kept_in_slice(wall, filter.classify(wall), 1.45, 1.55), 50);
}

TEST(RayGroundFilter, FlatGroundAndFarPointsAreUntouchedOutsideRange)
{
  RayGroundParams p;
  p.range_m = 2.0;
  const RayGroundFilter filter{p};
  auto xyz = surface([](double x) {return ramp(x, 25.0);});
  const auto drop = filter.classify(xyz);
  EXPECT_GT(kept_in_slice(xyz, drop, 2.05, 4.0), 0);  // beyond range: the slice is as before
  EXPECT_EQ(kept_in_slice(xyz, drop, 0.0, 1.9, 0.5), 0);
}
