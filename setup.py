from setuptools import find_packages, setup


setup(
    name="mark2",
    version="0.1.0",
    description="A Markdown file converter supporting multiple output formats",
    packages=find_packages("src"),
    package_dir={"": "src"},
    python_requires=">=3.10",
    install_requires=["markdown-it-py", "mdit-py-plugins"],
    entry_points={"console_scripts": ["mark2=mark2.main:main"]},
)
