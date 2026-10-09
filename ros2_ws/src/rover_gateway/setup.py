from setuptools import find_packages, setup

package_name = "rover_gateway"

setup(
    name=package_name,
    version="0.1.0",
    packages=find_packages(exclude=["test"]),
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml", "README.md"]),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="IKA Team",
    maintainer_email="TBD@example.invalid",
    description="ROS 2 to MQTT/API boundary; remote clients never require raw DDS.",
    license="TBD",
    entry_points={"console_scripts": []},
)
