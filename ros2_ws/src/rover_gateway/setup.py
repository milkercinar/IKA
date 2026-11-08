from glob import glob
import os

from setuptools import find_packages, setup

package_name = "rover_gateway"
# The Gateway validates against the repository's frozen MQTT contract and schemas;
# install copies so the node needs no source checkout at run time.
REPO = os.path.join("..", "..", "..")

setup(
    name=package_name,
    version="0.2.0",
    packages=find_packages(exclude=["test"]),
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml", "README.md"]),
        ("share/" + package_name + "/launch", glob("launch/*.launch.py")),
        ("share/" + package_name + "/contract", [os.path.join(REPO, "compatibility", "mqtt_contract.yaml")]),
        ("share/" + package_name + "/contract/schemas", glob(os.path.join(REPO, "interfaces", "schemas", "*.schema.json"))),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="IKA Team",
    maintainer_email="TBD@example.invalid",
    description="ROS 2 to MQTT/API boundary; remote clients never require raw DDS.",
    license="TBD",
    tests_require=["pytest"],
    entry_points={"console_scripts": ["telemetry_gateway = rover_gateway.telemetry_node:main"]},
)
