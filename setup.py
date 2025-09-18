#!/usr/bin/env python3
"""
Setup script for Image Comparison Tool
"""

from setuptools import setup, find_packages
import os

# Read the README file
def read_readme():
    with open("README.md", "r", encoding="utf-8") as fh:
        return fh.read()

# Read requirements
def read_requirements():
    with open("requirements.txt", "r", encoding="utf-8") as fh:
        return [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="image-comparison-tool",
    version="1.0.0",
    author="Sam Huang",
    author_email="sam831024@github.com",
    description="A Python GUI application for automated image comparison and validation",
    long_description=read_readme(),
    long_description_content_type="text/markdown",
    url="https://github.com/sam831024/image-comparison-tool",
    project_urls={
        "Bug Reports": "https://github.com/sam831024/image-comparison-tool/issues",
        "Source": "https://github.com/sam831024/image-comparison-tool",
        "Documentation": "https://github.com/sam831024/image-comparison-tool#readme",
    },
    packages=find_packages(),
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Developers",
        "Intended Audience :: Science/Research",
        "Topic :: Scientific/Engineering :: Image Processing",
        "Topic :: Software Development :: Quality Assurance",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.7",
    install_requires=read_requirements(),
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
            "black>=22.0.0",
            "flake8>=5.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "image-comparison-tool=simple_image_input_gui:main",
        ],
    },
    include_package_data=True,
    zip_safe=False,
    keywords="image comparison, computer vision, quality assurance, validation, gui, opencv",
)
