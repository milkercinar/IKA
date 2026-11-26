from glob import glob

from setuptools import find_packages, setup

package_name = "rover_survey"

setup(
    name=package_name,
    version="0.1.0",
    packages=find_packages(exclude=["test"]),
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml", "README.md"]),
        ("share/" + package_name + "/launch", glob("launch/*.launch.py")),
        ("share/" + package_name + "/config", glob("config/*.yaml")),
        ("share/" + package_name + "/behavior_trees", glob("behavior_trees/*.xml")),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="IKA Team",
    maintainer_email="TBD@example.invalid",
    description="SurveyArea orchestrator: bounded coverage lanes, detector evidence grid and survey status.",
    license="TBD",
    tests_require=["pytest"],
    entry_points={"console_scripts": [
        "survey_manager = rover_survey.survey_node:main",
        "mission_map_recorder = rover_survey.mission_map_node:recorder_main",
        "mission_map_player = rover_survey.mission_map_node:player_main",
    ]},
)
