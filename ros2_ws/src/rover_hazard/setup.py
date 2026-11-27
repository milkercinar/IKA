from glob import glob

from setuptools import find_packages, setup

package_name = "rover_hazard"

setup(
    name=package_name,
    version="0.1.0",
    packages=find_packages(exclude=["test"]),
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml", "README.md"]),
        ("share/" + package_name + "/launch", glob("launch/*.launch.py")),
        ("share/" + package_name + "/config", glob("config/*.yaml")),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="IKA Team",
    maintainer_email="TBD@example.invalid",
    description="Suspected-hazard zones from ground anomalies and the Nav2 keep-out mask (simulation).",
    license="TBD",
    tests_require=["pytest"],
    entry_points={"console_scripts": ["hazard_zone_manager = rover_hazard.hazard_node:main"]},
)
