// Slope-aware near-field ground removal for the 2D scan slice (EXP_TERRAIN_005, Oğuzhan 2026-12-03:
// "Eğimi tanıyan yakın alan").
//
// The level /sensors/lidar/scan keeps returns 0.15-1.0 m above flat ground. A 25 deg ramp face rises into that
// band 0.35 m ahead of the track front, so the front stop zone and Nav2's local obstacle layer read the ramp as
// a wall. This is the "ray ground filter" pattern (e.g. Autoware ray_ground_filter): per azimuth sector, walk
// outward from the rover in radial bins. A bin's ground estimate (a low percentile of its returns, robust to
// range noise) continues the ground when it rises no steeper than max_slope (+ tolerance) over the step from
// the last ground bin AND from the ground about `window` metres back (one short step can hide a steeper face);
// lower is always ground. Bins skipped between two ground bins (at most `gap` apart) get the interpolated
// ground. Returns within `band` above their bin's ground are dropped from the slice; everything
// standing higher (a rock, a wall, a box on the ramp) stays. Only within `range`.
// The band covers the rise inside one bin at max_slope plus the range noise; it stays below the slice's lower
// bound on flat ground (0.15 m), so on flat ground the slice is unchanged.
// Points are in base_link; the ground under the rover is z = -base_height. The 3D map (map_projection) uses
// the raw cloud and is not affected. Simulation placeholders, not vehicle measurements (the simulated LiDAR
// has 1 cm range noise; the real sensor's noise is TBD).

#pragma once

#include <algorithm>
#include <cmath>
#include <cstddef>
#include <limits>
#include <utility>
#include <vector>

namespace rover_navigation
{

struct RayGroundParams
{
  double max_slope_deg = 27.0;  // = map_projection max_slope_deg (lethal)
  double tolerance_m = 0.03;    // ~3 sigma of the simulated 1 cm range noise
  double window_m = 0.6;
  double band_m = 0.10;         // 0.1 m bin x tan 27 deg (0.05) + noise; < 0.15 m slice bound
  double percentile = 0.1;      // bin ground = this percentile of its returns
  double gap_m = 0.5;           // longest run of rejected/empty bins bridged by interpolation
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
    std::vector<int> cell(n, -1);
    // (cell, point index) of every finite point in range, grouped by cell and sorted by height.
    std::vector<std::pair<int, std::size_t>> order;
    order.reserve(n);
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
      cell[i] = s * bins_ + b;
      order.emplace_back(cell[i], i);
    }
    std::sort(order.begin(), order.end(), [&xyz](const auto & a, const auto & b) {
        return a.first != b.first ? a.first < b.first : xyz[3 * a.second + 2] < xyz[3 * b.second + 2];
      });
    const double nan = std::numeric_limits<double>::quiet_NaN();
    std::vector<double> low(static_cast<std::size_t>(sectors_) * bins_, nan), low_r(low.size(), 0.0);
    for (std::size_t g = 0; g < order.size(); ) {
      std::size_t e = g;
      while (e < order.size() && order[e].first == order[g].first) {
        ++e;
      }
      const std::size_t pick = g + static_cast<std::size_t>(p_.percentile * static_cast<double>(e - g - 1));
      const std::size_t i = order[pick].second;
      low[order[g].first] = xyz[3 * i + 2];
      low_r[order[g].first] = std::hypot(xyz[3 * i], xyz[3 * i + 1]);
      g = e;
    }
    // Per sector, the ground height of every bin (NaN: not ground or no returns).
    std::vector<double> ground(low.size(), nan);
    std::vector<double> hist_r, hist_g;
    std::vector<int> last_bin;
    for (int s = 0; s < sectors_; ++s) {
      hist_r.assign(1, 0.0);
      hist_g.assign(1, -p_.base_height_m);
      last_bin.clear();
      for (int b = 0; b < bins_; ++b) {
        const int c = s * bins_ + b;
        if (!std::isfinite(low[c])) {
          continue;
        }
        const double r = low_r[c], z = low[c];
        bool ok = z - hist_g.back() <= std::max(0.0, r - hist_r.back()) * tan_ + p_.tolerance_m;
        if (ok && hist_r.back() > 0.0) {
          // the ground entry at least window_m back (the oldest one when the history is shorter)
          std::size_t k = hist_r.size() - 1;
          while (k > 0 && hist_r[k] > r - p_.window_m) {
            --k;
          }
          ok = z - hist_g[k] <= std::max(0.0, r - hist_r[k]) * tan_ + p_.tolerance_m;
        }
        if (ok) {
          // A sparse bin's noisy estimate can break the chain for one bin: when the walk continues within
          // gap_m, the bins in between get the interpolated ground (anything standing on it stays above band).
          const int last = last_bin.empty() ? -1 : last_bin.back();
          if (last >= 0 && r - hist_r.back() <= p_.gap_m) {
            for (int g = last + 1; g < b; ++g) {
              const int cg = s * bins_ + g;
              const double rg = (g + 0.5) * p_.bin_m;
              const double t = std::clamp((rg - hist_r.back()) / std::max(r - hist_r.back(), 1e-6), 0.0, 1.0);
              ground[cg] = hist_g.back() + t * (z - hist_g.back());
            }
          }
          hist_r.push_back(r);
          hist_g.push_back(z);
          last_bin.push_back(b);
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
