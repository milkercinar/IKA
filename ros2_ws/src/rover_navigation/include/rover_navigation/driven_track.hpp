// EXP_NAV_017 (EXP_NAV_003 "afallama", owner decision 2026-12-04/06: "geldiği yoldan geri çekilme"):
// the body's own driven track in the map frame and the retreat along it. Header-only, no ROS, unit tested.
//
// The track is a simple breadcrumb trail from the past to the rover: while the rover drives it grows; when the
// rover comes back over its own recent track (reversing, or driving back the same way) the trail is cut back to the
// point it returned to, so it never contains a loop that would lead the retreat forward again.
#ifndef ROVER_NAVIGATION__DRIVEN_TRACK_HPP_
#define ROVER_NAVIGATION__DRIVEN_TRACK_HPP_

#include <cmath>
#include <cstddef>
#include <deque>
#include <limits>
#include <vector>

namespace rover_navigation
{

struct TrackParams
{
  double step_m = 0.1;               // spacing of the breadcrumbs
  double backtrack_window_m = 2.0;   // how far back along the trail a return is recognised
  double backtrack_tolerance_m = 0.25;  // a pose this close to an earlier breadcrumb is a return to it
  double jump_reset_m = 2.0;         // a pose jump larger than this (relocalisation) starts a new trail
  double max_length_m = 300.0;       // older breadcrumbs are dropped
  double on_track_tolerance_m = 1.0;  // a retreat needs the rover this close to its trail
  double min_retreat_m = 0.3;        // shorter retreats are not offered
};

struct TrackPoint
{
  double x;
  double y;
};

class DrivenTrack
{
public:
  explicit DrivenTrack(TrackParams params = TrackParams())
  : p_(params) {}

  void clear() {points_.clear(); length_ = 0.0;}
  const std::deque<TrackPoint> & points() const {return points_;}
  double length() const {return length_;}

  // Feed the rover position (map frame) at any rate.
  void add(double x, double y)
  {
    if (points_.empty()) {
      points_.push_back({x, y});
      return;
    }
    const double d_last = dist(points_.back(), x, y);
    if (d_last > p_.jump_reset_m) {
      clear();
      points_.push_back({x, y});
      return;
    }
    if (d_last < p_.step_m) {
      return;
    }
    // A return over the recent trail: cut back to the breadcrumb returned to.
    double along = 0.0;
    std::size_t best = points_.size();
    double best_d = std::numeric_limits<double>::infinity();
    for (std::size_t k = points_.size() - 1; k > 0; --k) {
      along += dist(points_[k], points_[k - 1].x, points_[k - 1].y);
      if (along > p_.backtrack_window_m) {
        break;
      }
      const double d = dist(points_[k - 1], x, y);
      if (d < best_d) {
        best_d = d;
        best = k - 1;
      }
    }
    if (best < points_.size() && best_d < p_.backtrack_tolerance_m && best_d < d_last) {
      while (points_.size() > best + 1) {
        const TrackPoint gone = points_.back();
        points_.pop_back();
        length_ -= dist(points_.back(), gone.x, gone.y);
      }
      return;
    }
    length_ += d_last;
    points_.push_back({x, y});
    while (length_ > p_.max_length_m && points_.size() > 2) {
      length_ -= dist(points_[1], points_[0].x, points_[0].y);
      points_.pop_front();
    }
  }

  // The retreat from (x, y): the rover position, then the trail backwards from the breadcrumb nearest the rover
  // until `distance` metres are covered (or the trail starts). Empty when the rover is not on its trail or the
  // retreat would be shorter than min_retreat_m.
  std::vector<TrackPoint> retreat(double x, double y, double distance) const
  {
    std::vector<TrackPoint> out;
    if (points_.empty()) {
      return out;
    }
    std::size_t nearest = 0;
    double nearest_d = std::numeric_limits<double>::infinity();
    for (std::size_t k = points_.size(); k-- > 0; ) {
      const double d = dist(points_[k], x, y);
      if (d < nearest_d) {
        nearest_d = d;
        nearest = k;
      }
    }
    if (nearest_d > p_.on_track_tolerance_m) {
      return out;
    }
    // The rover may already be past the nearest breadcrumb in the retreat direction (a trail cut back on a
    // reverse ends at a breadcrumb up to one step ahead of the rover): start from the one before it, so the
    // retreat never points forward first.
    std::size_t first = nearest;
    if (nearest > 0) {
      const TrackPoint & a = points_[nearest];
      const TrackPoint & b = points_[nearest - 1];
      if ((x - a.x) * (b.x - a.x) + (y - a.y) * (b.y - a.y) > 0.0) {
        first = nearest - 1;
      }
    }
    out.push_back({x, y});
    double covered = 0.0;
    for (std::size_t k = first + 1; k-- > 0; ) {
      const TrackPoint & q = points_[k];
      const double d = dist(out.back(), q.x, q.y);
      if (d < 1e-6) {
        continue;
      }
      out.push_back(q);
      covered += d;
      if (covered >= distance) {
        break;
      }
    }
    if (covered < p_.min_retreat_m) {
      out.clear();
    }
    return out;
  }

  // Heading of the rover when it drove through retreat point k (the reverse of the retreat direction), so a
  // reversing controller keeps the body heading along the trail.
  static double driven_heading(const std::vector<TrackPoint> & r, std::size_t k)
  {
    const std::size_t a = (k + 1 < r.size()) ? k + 1 : k;
    const std::size_t b = (k + 1 < r.size()) ? k : k - 1;
    return std::atan2(r[b].y - r[a].y, r[b].x - r[a].x);
  }

private:
  static double dist(const TrackPoint & a, double x, double y) {return std::hypot(a.x - x, a.y - y);}

  TrackParams p_;
  std::deque<TrackPoint> points_;
  double length_ = 0.0;
};

}  // namespace rover_navigation

#endif  // ROVER_NAVIGATION__DRIVEN_TRACK_HPP_
