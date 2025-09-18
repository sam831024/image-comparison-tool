#!/usr/bin/env python3
"""
Configuration file for Image Comparison Tool

This file contains default configuration settings that can be modified
to customize the behavior of the Image Comparison Tool.
"""

import os

# Application Settings
APP_NAME = "Image Comparison Tool"
APP_VERSION = "1.0.0"
APP_AUTHOR = "Sam Huang"

# Default Paths
DEFAULT_OUTPUT_DIR = os.path.expanduser("~/Desktop")
DEFAULT_TEMP_DIR = os.path.join(os.path.expanduser("~"), "temp", "image_comparison")

# Image Processing Settings
DEFAULT_SIMILARITY_THRESHOLD = 99.95  # Percentage threshold for pass/fail
DEFAULT_SECTION_SIZE = 50  # Size of image sections for comparison (50x50 pixels)
DEFAULT_BLUR_KERNEL_SIZE = 5  # Kernel size for Gaussian blur
DEFAULT_THRESHOLD_VALUE = 127  # Threshold value for binary conversion

# Supported Image Formats
SUPPORTED_IMAGE_EXTENSIONS = ('.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif')

# GUI Settings
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 800
WINDOW_BACKGROUND_COLOR = '#f0f0f0'

# Colors
COLORS = {
    'primary': '#4CAF50',
    'secondary': '#2196F3',
    'success': '#4CAF50',
    'error': '#f44336',
    'warning': '#ff9800',
    'info': '#2196F3',
    'background': '#f0f0f0',
    'text': '#333333',
    'text_secondary': '#666666'
}

# Font Settings
FONTS = {
    'title': ('Arial', 18, 'bold'),
    'heading': ('Arial', 14, 'bold'),
    'body': ('Arial', 12),
    'small': ('Arial', 10),
    'button': ('Arial', 10, 'bold')
}

# Processing Settings
MAX_IMAGE_SIZE = (4000, 4000)  # Maximum image dimensions
MIN_IMAGE_SIZE = (50, 50)      # Minimum image dimensions
MAX_CONCURRENT_PROCESSES = 4   # Maximum number of concurrent image processing tasks

# Logging Settings
LOG_LEVEL = "INFO"  # DEBUG, INFO, WARNING, ERROR, CRITICAL
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_FILE = "image_comparison.log"

# XML Output Settings
XML_ENCODING = "UTF-8"
XML_INDENT = "    "  # 4 spaces for indentation
XML_VERSION = "1.0"

# Performance Settings
ENABLE_PROGRESS_BARS = True
ENABLE_DEBUG_OUTPUT = False
CACHE_PROCESSED_IMAGES = True
MAX_CACHE_SIZE = 100  # Maximum number of cached images

# Error Handling
MAX_RETRY_ATTEMPTS = 3
RETRY_DELAY = 1  # seconds
SHOW_DETAILED_ERRORS = True

# File Naming Conventions
OUTPUT_FILE_PREFIX = "image_comparison"
XML_FILE_NAME = "consolidated_test_results.xml"
SECTIONS_FOLDER_SUFFIX = "_sections"
NO_BACKGROUND_SUFFIX = "_no_background"

# Validation Rules
MIN_SIMILARITY_THRESHOLD = 50.0   # Minimum allowed threshold
MAX_SIMILARITY_THRESHOLD = 100.0  # Maximum allowed threshold
MIN_SECTION_SIZE = 10             # Minimum section size
MAX_SECTION_SIZE = 200            # Maximum section size

def get_config_value(key, default=None):
    """
    Get configuration value with environment variable override
    
    Args:
        key (str): Configuration key
        default: Default value if key not found
    
    Returns:
        Configuration value or default
    """
    # Check environment variable first
    env_key = f"IMAGE_COMPARISON_{key.upper()}"
    env_value = os.environ.get(env_key)
    
    if env_value is not None:
        # Try to convert to appropriate type
        try:
            if isinstance(default, bool):
                return env_value.lower() in ('true', '1', 'yes', 'on')
            elif isinstance(default, int):
                return int(env_value)
            elif isinstance(default, float):
                return float(env_value)
            else:
                return env_value
        except ValueError:
            pass
    
    # Return default value
    return globals().get(key, default)

def validate_config():
    """
    Validate configuration settings
    
    Returns:
        bool: True if configuration is valid, False otherwise
    """
    errors = []
    
    # Validate similarity threshold
    if not (MIN_SIMILARITY_THRESHOLD <= DEFAULT_SIMILARITY_THRESHOLD <= MAX_SIMILARITY_THRESHOLD):
        errors.append(f"Similarity threshold must be between {MIN_SIMILARITY_THRESHOLD} and {MAX_SIMILARITY_THRESHOLD}")
    
    # Validate section size
    if not (MIN_SECTION_SIZE <= DEFAULT_SECTION_SIZE <= MAX_SECTION_SIZE):
        errors.append(f"Section size must be between {MIN_SECTION_SIZE} and {MAX_SECTION_SIZE}")
    
    # Validate paths
    if not os.path.exists(os.path.dirname(DEFAULT_OUTPUT_DIR)):
        errors.append(f"Output directory parent does not exist: {os.path.dirname(DEFAULT_OUTPUT_DIR)}")
    
    if errors:
        print("Configuration validation errors:")
        for error in errors:
            print(f"  - {error}")
        return False
    
    return True

def print_config():
    """Print current configuration settings"""
    print("Image Comparison Tool Configuration:")
    print("=" * 40)
    print(f"App Name: {APP_NAME}")
    print(f"Version: {APP_VERSION}")
    print(f"Author: {APP_AUTHOR}")
    print(f"Output Directory: {DEFAULT_OUTPUT_DIR}")
    print(f"Similarity Threshold: {DEFAULT_SIMILARITY_THRESHOLD}%")
    print(f"Section Size: {DEFAULT_SECTION_SIZE}x{DEFAULT_SECTION_SIZE}")
    print(f"Supported Formats: {', '.join(SUPPORTED_IMAGE_EXTENSIONS)}")
    print(f"Window Size: {WINDOW_WIDTH}x{WINDOW_HEIGHT}")
    print(f"Max Concurrent Processes: {MAX_CONCURRENT_PROCESSES}")
    print(f"Debug Output: {ENABLE_DEBUG_OUTPUT}")
    print(f"Progress Bars: {ENABLE_PROGRESS_BARS}")

if __name__ == "__main__":
    print_config()
    print("\nConfiguration validation:", "PASSED" if validate_config() else "FAILED")
