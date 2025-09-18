# Project Structure

This document describes the structure and organization of the Image Comparison Tool project.

## Directory Structure

```
image-comparison-tool/
├── README.md                           # Main project documentation
├── LICENSE                             # MIT License
├── CONTRIBUTING.md                     # Contribution guidelines
├── CHANGELOG.md                        # Version history and changes
├── PROJECT_STRUCTURE.md                # This file
├── requirements.txt                    # Python dependencies
├── setup.py                           # Package installation script
├── install.py                         # Installation helper script
├── config.py                          # Configuration settings
├── simple_image_input_gui.py          # Main application file
├── example_usage.py                   # Usage examples
├── test_basic_functionality.py        # Basic functionality tests
├── .gitignore                         # Git ignore rules
└── docs/                              # Additional documentation (optional)
    ├── installation.md
    ├── usage.md
    └── api_reference.md
```

## File Descriptions

### Core Application Files

- **`simple_image_input_gui.py`** - Main application file containing:
  - `SimpleImageInputGUI` class - Main GUI application
  - Image processing functions (background removal, splitting, comparison)
  - XML generation functions
  - GUI event handlers and UI components

### Configuration and Setup

- **`config.py`** - Configuration settings and constants
- **`setup.py`** - Package installation script for pip
- **`install.py`** - Helper script for easy installation
- **`requirements.txt`** - Python package dependencies

### Documentation

- **`README.md`** - Main project documentation with:
  - Project description and features
  - Installation instructions
  - Usage guide
  - Configuration options
  - Troubleshooting

- **`CONTRIBUTING.md`** - Guidelines for contributors
- **`CHANGELOG.md`** - Version history and changes
- **`PROJECT_STRUCTURE.md`** - This file

### Examples and Testing

- **`example_usage.py`** - Example scripts showing how to use the tool
- **`test_basic_functionality.py`** - Basic functionality tests

### Project Management

- **`.gitignore`** - Git ignore rules for version control
- **`LICENSE`** - MIT License file

## Key Classes and Functions

### Main Application Class

```python
class SimpleImageInputGUI:
    """Main GUI application class"""
    
    def __init__(self, root):
        """Initialize the GUI application"""
    
    def setup_ui(self):
        """Set up the user interface"""
    
    def browse_target_folder(self):
        """Browse for target images folder"""
    
    def browse_golden_image(self):
        """Browse for golden reference image"""
    
    def start_complete_workflow(self):
        """Start the complete processing workflow"""
    
    def process_background_removal(self):
        """Process background removal for all images"""
    
    def process_image_splitting(self):
        """Process image splitting into sections"""
    
    def process_image_comparison(self):
        """Process image comparison and generate XML"""
```

### Core Processing Functions

```python
def remove_background(input_path, output_path):
    """Remove background from an image"""

def split_image_by_pixels(input_path, output_path):
    """Split image into smaller sections"""

def calculate_hamming_distance(img1, img2):
    """Calculate Hamming distance between two images"""

def compare_folders_for_consolidated_xml(folder1_path, folder2_path):
    """Compare images and return results for XML generation"""

def generate_xml_result(file_name, validation_result, results, failed_sections):
    """Generate XML content for test results"""
```

## Dependencies

### Required Packages

- **opencv-python** - Computer vision and image processing
- **numpy** - Numerical operations and array handling
- **Pillow (PIL)** - Image manipulation and format conversion
- **pandas** - Data manipulation (for legacy support)
- **openpyxl** - Excel file handling (for legacy support)

### Optional Packages

- **matplotlib** - Plotting and visualization
- **pytest** - Testing framework
- **pytest-cov** - Test coverage

## Configuration

The application can be configured through:

1. **`config.py`** - Default configuration settings
2. **Environment variables** - Override default settings
3. **Command line arguments** - Runtime configuration
4. **GUI settings** - User interface preferences

## Output Structure

When processing images, the tool creates the following output structure:

```
Desktop/
├── consolidated_test_results.xml       # Main XML report
├── golden_image_name/                  # Golden image folder
│   ├── golden_image_name_no_background.png
│   └── golden_image_name_no_background_sections/
│       ├── section_1.png
│       ├── section_2.png
│       └── ...
├── target_image_1/                     # Target image 1 folder
│   ├── target_image_1_no_background.png
│   └── target_image_1_no_background_sections/
│       ├── section_1.png
│       ├── section_2.png
│       └── ...
└── target_image_2/                     # Target image 2 folder
    ├── target_image_2_no_background.png
    └── target_image_2_no_background_sections/
        ├── section_1.png
        ├── section_2.png
        └── ...
```

## Development Workflow

### Adding New Features

1. Create a feature branch
2. Implement the feature
3. Add tests
4. Update documentation
5. Submit pull request

### Testing

```bash
# Run basic tests
python test_basic_functionality.py

# Run with pytest (if installed)
pytest test_basic_functionality.py

# Run example usage
python example_usage.py
```

### Building and Distribution

```bash
# Install in development mode
pip install -e .

# Build distribution packages
python setup.py sdist bdist_wheel

# Install from requirements
pip install -r requirements.txt
```

## Code Organization Principles

1. **Separation of Concerns** - GUI, processing, and utility functions are separated
2. **Modularity** - Functions are focused and reusable
3. **Error Handling** - Comprehensive error handling throughout
4. **Documentation** - Clear docstrings and comments
5. **Configuration** - Centralized configuration management
6. **Testing** - Basic functionality tests included

## Future Enhancements

Potential areas for future development:

1. **Command Line Interface** - CLI version of the tool
2. **Web Interface** - Browser-based interface
3. **API Endpoints** - REST API for integration
4. **Database Integration** - Store results in database
5. **Advanced Algorithms** - Machine learning-based comparison
6. **Cloud Deployment** - Cloud-based processing
7. **Batch Processing** - Enhanced batch processing capabilities
8. **Plugin System** - Extensible plugin architecture

## Maintenance

### Regular Tasks

1. **Update Dependencies** - Keep packages up to date
2. **Security Updates** - Monitor for security vulnerabilities
3. **Performance Optimization** - Profile and optimize code
4. **Documentation Updates** - Keep documentation current
5. **Bug Fixes** - Address reported issues
6. **Feature Requests** - Implement requested features

### Monitoring

- Monitor GitHub issues and pull requests
- Track dependency updates and security advisories
- Monitor user feedback and feature requests
- Track performance metrics and usage patterns
