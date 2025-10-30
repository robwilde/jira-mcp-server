"""Setup script for Jira MCP Server."""

from setuptools import setup, find_packages

setup(
    name="jira-mcp-server",
    version="0.1.0",
    description="Jira MCP Server for accessing Jira issues via Model Context Protocol",
    author="Your Name",
    author_email="your-email@example.com",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    install_requires=[
        "mcp>=1.0.0",
        "jira>=3.5.0",
        "python-dotenv>=1.0.0",
        "httpx>=0.27.0",
    ],
    entry_points={
        "console_scripts": [
            "jira-mcp-server=jira_mcp.server:main",
        ],
    },
    python_requires=">=3.10",
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
)
