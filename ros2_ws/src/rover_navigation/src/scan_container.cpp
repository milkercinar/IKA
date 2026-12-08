// Component container for lidar_scan_container (LidarSelfFilter + pointcloud_to_laserscan) with a safe
// shutdown order. Same services and executor as rclcpp_components' component_container.
//
// Why (EXP_SHUTDOWN_001): the stock container destroys its ComponentManager first. That unloads the
// component libraries (dlclose). Only then is the executor destroyed, and its memory strategy still holds
// the intra-process subscription waitables. Their control blocks live in the unloaded libraries, so the
// last release segfaults:
//   librclcpp AllocatorMemoryStrategy::~AllocatorMemoryStrategy -> ~vector<shared_ptr<Waitable>>
//   (kernel log 2026-12-03 21:20:47, EXP_RELEASE_005 attempt 2 rough run 8; İlker's full check 4/5).
// Here the executor goes first, while every library is still loaded; then the manager and its components.
#include <memory>

#include "rclcpp/rclcpp.hpp"
#include "rclcpp_components/component_manager.hpp"

int main(int argc, char * argv[])
{
  rclcpp::init(argc, argv);
  auto executor = std::make_shared<rclcpp::executors::SingleThreadedExecutor>();
  auto manager = std::make_shared<rclcpp_components::ComponentManager>(executor);
  executor->add_node(manager);
  executor->spin();
  executor->remove_node(manager);
  executor.reset();  // releases the cached waitables while the component libraries are loaded
  manager.reset();   // destroys the components, then unloads their libraries
  rclcpp::shutdown();
  return 0;
}
