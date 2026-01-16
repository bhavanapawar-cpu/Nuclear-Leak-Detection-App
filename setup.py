"""
Setup script for Nuclear Leak Detection System
"""
from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="nuclear-leak-detector",
    version="1.0.0",
    author="Nuclear Leak Detection Team",
    description="A comprehensive data mining and machine learning system for detecting leaks in nuclear power plants",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/nuclear-leak-detector",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Science/Research",
        "Topic :: Scientific/Engineering",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
)

