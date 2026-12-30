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
    install_requires=[
        "fastapi>=0.110",
        "httpx>=0.27",
        "python-dotenv>=1",
        "uvicorn>=0.29",
    ],
    extras_require={
        "test": [
            "httpx>=0.27",
            "pytest>=8",
        ],
    },
)