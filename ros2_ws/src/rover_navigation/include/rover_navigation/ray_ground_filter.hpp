// Slope-aware near-field ground removal for the 2D scan slice (EXP_TERRAIN_005, Oğuzhan 2026-12-03:
// "Eğimi tanıyan yakın alan").
//
// The level /sensors/lidar/scan keeps returns 0.15-1.0 m above flat ground. A 25 deg ramp face rises into that
// band 0.35 m ahead of the track front, so the front stop zone and Nav2's local obstacle layer read the ramp as
// a wall. This is the "ray ground filter" pattern (e.g. Autoware ray_ground_filter): per azimuth sector, walk
// outward from the rover in radial bins; a bin's lowest return continues the ground when it rises no steeper
// than max_slope over the step from the last ground bin AND over the last `window` metres (a single step can
// hide a steeper face; lower is always ground). Returns within `band` above their bin's ground are dropped from
// the slice; everything standing higher (a rock, a wall, a box on the ramp) stays. Only within `range`.
// Points are in base_link; the ground under the rover is z = -base_height. The 3D map (map_projection) uses
// the raw cloud and is not affected. Simulation placeholders, not vehicle measurements.

#pragma once

#include <cmath>
#include <cstddef>
#include <limits>
#include <vector>

namespace rover_navigation
{

struct RayGroundParams
{
  double max_slope_deg = 27.0;  // = map_projection max_slope_deg (lethal)
  double tolerance_m = 0.01;
  double window_m = 0.4;
  double band_m = 0.06;
  double range_m = 6.0;
  double bin_m = 0.1;
  double sector_deg = 1.0;
  double base_height_m = 0.12;
};

class RayGroundFilter
{
public:
  explicit RayGroundFilter(const RayGroundParams & p)
  : p_(p),
    tan_(std::tan(p.max_slope_deg * M_PI / 180.0)),
    sectors_(static_cast<int>(std::ceil(360.0 / p.sector_deg))),
    bins_(static_cast<int>(std::ceil(p.range_m / p.bin_m)))
  {}

  // xyz: base_link points (x0 y0 z0 x1 ...). Returns one flag per point: true = ground, drop from the slice.
  std::vector<bool> classify(const std::vector<float> & xyz) const
  {
    const std::size_t n = xyz.size() / 3;
    const double inf = std::numeric_limits<double>::infinity();
    std::vector<double> lowest(static_cast<std::size_t>(sectors_) * bins_, inf);
    std::vector<double> lowest_r(lowest.size(), 0.0);  // range of each bin's lowest return
    std::vector<int> cell(n, -1);
    for (std::size_t i = 0; i < n; ++i) {
      const double x = xyz[3 * i], y = xyz[3 * i + 1], z = xyz[3 * i + 2];
      if (!std::isfinite(x) || !std::isfinite(y) || !std::isfinite(z)) {
        continue;
      }
      const double r = std::hypot(x, y);
      if (r >= p_.range_m) {
        continue;
      }
      double az = std::atan2(y, x) * 180.0 / M_PI;
      if (az < 0.0) {
        az += 360.0;
      }
      const int s = std::min(static_cast<int>(az / p_.sector_deg), sectors_ - 1);
      const int b = std::min(static_cast<int>(r / p_.bin_m), bins_ - 1);
      const int c = s * bins_ + b;
      cell[i] = c;
      if (z < lowest[c]) {
        lowest[c] = z;
        lowest_r[c] = r;
      }
    }
    // Per sector, the ground height of every bin (NaN: no ground decided there).
    std::vector<double> ground(lowest.size(), std::numeric_limits<double>::quiet_NaN());
    std::vector<double> hist_r, hist_g;
    for (int s = 0; s < sectors_; ++s) {
      hist_r.assign(1, 0.0);
      hist_g.assign(1, -p_.base_height_m);
      for (int b = 0; b < bins_; ++b) {
        const int c = s * bins_ + b;
        if (!std::isfinite(lowest[c])) {
          continue;
        }
        const double r = lowest_r[c];
        const double z = lowest[c];
        const double rl = hist_r.back(), gl = hist_g.back();
        bool ok = z - gl <= (r - rl) * tan_ + p_.tolerance_m;
        if (ok && r - p_.window_m > 0.0) {
          // the ground entry nearest to window_m back (at least window_m back when available)
          std::size_t k = hist_r.size() - 1;
          while (k > 0 && hist_r[k] > r - p_.window_m) {
            --k;
          }
          ok = z - hist_g[k] <= (r - hist_r[k]) * tan_ + p_.tolerance_m;
        }
        if (ok) {
          hist_r.push_back(r);
          hist_g.push_back(z);
          ground[c] = z;
        }
      }
    }
    std::vector<bool> drop(n, false);
    for (std::size_t i = 0; i < n; ++i) {
      if (cell[i] >= 0 && std::isfinite(ground[cell[i]])) {
        drop[i] = xyz[3 * i + 2] <= ground[cell[i]] + p_.band_m;
      }
    }
    return drop;
  }

private:
  RayGroundParams p_;
  double tan_;
  int sectors_;
  int bins_;
};

}  // namespace rover_navigation
