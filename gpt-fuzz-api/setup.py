from setuptools import setup, find_packages

setup(
    name="gpt-fuzz-api",
    version="0.1.0",
    description="LLM-powered smart API fuzzer that understands business logic",
    author="You",
    packages=find_packages(),
    install_requires=[
        "pyyaml>=6.0",
        "requests>=2.28",
        "rich>=13.0",
        "openai>=1.0.0",
        "jsonschema>=4.0"
    ],
    entry_points={
        "console_scripts": [
            "gpt-fuzz=core.cli:main",
        ],
    },
    python_requires=">=3.8",
)
