from setuptools import find_packages, setup

setup(
    name="thought",
    version="1.0",
    packages=find_packages(),
    entry_points={
        "console_scripts": [
            "thought=thought_museum.cli:main",
        ],
    },
)