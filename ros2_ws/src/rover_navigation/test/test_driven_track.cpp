// EXP_NAV_017: the driven track and the retreat along it.

#include <gtest/gtest.h>

#include <cmath>
#include <vector>

#include "rover_navigation/driven_track.hpp"

using rover_navigation::DrivenTrack;
using rover_navigation::TrackPoint;

namespace
{
void drive(DrivenTrack & t, double x0, double y0, double x1, double y1, double ds = 0.02)
{
  const double n = std::ceil(std::hypot(x1 - x0, y1 - y0) / ds);
  for (int k = 0; k <= n; ++k) {
    t.add(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n);
  }
}

double length(const std::vector<TrackPoint> & r)
{
  double s = 0.0;
  for (std::size_t k = 1; k < r.size(); ++k) {
    s += std::hypot(r[k].x - r[k - 1].x, r[k].y - r[k - 1].y);
  }
  return s;
}
}  // namespace

TEST(DrivenTrack, RetreatGoesBackTheWayItCame)
{
  DrivenTrack t;
  drive(t, 0, 0, 3, 0);   // east
  drive(t, 3, 0, 3, 2);   // then north
  const auto r = t.retreat(3.0, 2.0, 1.5);
  ASSERT_GE(r.size(), 3u);
  EXPECT_NEAR(r.front().x, 3.0, 1e-9);
  EXPECT_NEAR(r.front().y, 2.0, 1e-9);
  EXPECT_NEAR(length(r), 1.5, 0.11);
  for (const auto & q : r) {   // straight back south along x = 3, never across ground not driven
    EXPECT_NEAR(q.x, 3.0, 1e-6);
  }
  EXPECT_NEAR(r.back().y, 0.5, 0.11);
}

TEST(DrivenTrack, RetreatRoundsTheCorner)
{
  DrivenTrack t;
  drive(t, 0, 0, 3, 0);
  drive(t, 3, 0, 3, 1);
  const auto r = t.retreat(3.0, 1.0, 2.0);
  EXPECT_NEAR(length(r), 2.0, 0.11);
  EXPECT_NEAR(r.back().x, 2.0, 0.11);   // 1 m south, then 1 m west: along the corner, not across it
  EXPECT_NEAR(r.back().y, 0.0, 1e-6);
}

TEST(DrivenTrack, ReversingCutsTheTrailBack)
{
  DrivenTrack t;
  drive(t, 0, 0, 4, 0);
  drive(t, 4, 0, 2.5, 0);   // reversed 1.5 m
  EXPECT_NEAR(t.points().back().x, 2.5, 0.11);
  EXPECT_NEAR(t.length(), 2.5, 0.11);
  const auto r = t.retreat(2.5, 0.0, 1.0);   // a second retreat continues backwards, never forward to x = 4
  for (const auto & q : r) {
    EXPECT_LE(q.x, 2.5 + 1e-6);
  }
  EXPECT_NEAR(r.back().x, 1.5, 0.11);
}

TEST(DrivenTrack, ForwardDrivingIsNotABacktrack)
{
  DrivenTrack t;
  drive(t, 0, 0, 2, 0);
  // gentle left arc of radius 1 m through 90 deg
  for (int k = 0; k <= 90; ++k) {
    const double a = k * M_PI / 180.0;
    t.add(2.0 + std::sin(a), 1.0 - std::cos(a));
  }
  EXPECT_NEAR(t.length(), 2.0 + M_PI / 2.0, 0.1);
}

TEST(DrivenTrack, NoRetreatOffTheTrailOrTooShort)
{
  DrivenTrack t;
  EXPECT_TRUE(t.retreat(0, 0, 1.5).empty());   // nothing driven yet (spawn)
  drive(t, 0, 0, 0.2, 0);
  EXPECT_TRUE(t.retreat(0.2, 0, 1.5).empty());   // 0.2 m < min_retreat_m
  drive(t, 0.2, 0, 3, 0);
  EXPECT_TRUE(t.retreat(3.0, 1.5, 1.5).empty());   // 1.5 m beside the trail
  EXPECT_FALSE(t.retreat(3.0, 0.3, 1.5).empty());  // localisation offset within on_track_tolerance_m
}

TEST(DrivenTrack, JumpStartsANewTrail)
{
  DrivenTrack t;
  drive(t, 0, 0, 3, 0);
  t.add(10.0, 0.0);   // relocalisation jump
  EXPECT_EQ(t.points().size(), 1u);
  EXPECT_TRUE(t.retreat(10.0, 0.0, 1.5).empty());
}

TEST(DrivenTrack, HeadingIsTheDrivenDirection)
{
  DrivenTrack t;
  drive(t, 0, 0, 3, 0);   // driven east
  const auto r = t.retreat(3.0, 0.0, 1.0);
  ASSERT_GE(r.size(), 2u);
  for (std::size_t k = 0; k < r.size(); ++k) {
    EXPECT_NEAR(DrivenTrack::driven_heading(r, k), 0.0, 1e-6);   // body keeps facing east while reversing
  }
}

TEST(DrivenTrack, OldTrackIsDropped)
{
  rover_navigation::TrackParams p;
  p.max_length_m = 5.0;
  DrivenTrack t(p);
  drive(t, 0, 0, 20, 0);
  EXPECT_LE(t.length(), 5.0 + 1e-9);
  EXPECT_GE(t.points().front().x, 14.9);
}
