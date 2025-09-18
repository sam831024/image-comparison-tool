# Image Comparison Tool

A Python GUI application for automated image comparison and validation using computer vision techniques. This tool processes multiple target images against a golden reference image, performs background removal, image splitting, and generates detailed comparison reports in XML format.

## Features

- **Multi-Image Processing**: Process multiple target images from a folder simultaneously
- **Background Removal**: Automatic background removal using computer vision techniques
- **Image Splitting**: Intelligent image segmentation for detailed comparison
- **Similarity Analysis**: Hamming distance-based similarity calculation
- **Pass/Fail Validation**: Automated validation with configurable thresholds (default: 99.95%)
- **XML Report Generation**: Consolidated XML reports with detailed results
- **User-Friendly GUI**: Intuitive Tkinter-based interface

## Screenshots

The application provides a clean, modern interface for:
- Selecting target image folders
- Choosing golden reference images
- Monitoring processing progress
- Viewing detailed comparison results

## Installation

### Prerequisites

- Python 3.7 or higher
- pip package manager

### Quick Install

1. Clone the repository:
```bash
git clone https://github.com/sam831024/image-comparison-tool.git
cd image-comparison-tool
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
python simple_image_input_gui.py
```

### Manual Installation

If you prefer to install dependencies manually:

```bash
pip install opencv-python pillow numpy pandas openpyxl
```

## Usage

### Basic Workflow

1. **Launch the Application**
   ```bash
   python simple_image_input_gui.py
   ```

2. **Select Target Images**
   - Click "Browse Folder" to select a folder containing target images
   - Supported formats: JPG, JPEG, PNG, BMP, TIFF

3. **Select Golden Image**
   - Click "Browse" to select your reference/golden image
   - This image will be used as the standard for comparison

4. **Run Complete Workflow**
   - Click "Run Complete Workflow" to process all images
   - The tool will automatically:
     - Remove backgrounds from all images
     - Split images into sections for detailed analysis
     - Compare each target image against the golden image
     - Generate a consolidated XML report

### Processing Steps

The application performs the following steps automatically:

1. **Background Removal**: Uses computer vision to remove backgrounds from images
2. **Image Splitting**: Divides images into smaller sections for detailed comparison
3. **Similarity Analysis**: Calculates Hamming distance between corresponding sections
4. **Validation**: Determines pass/fail based on similarity threshold (99.95%)
5. **Report Generation**: Creates consolidated XML report with all results

### Output Files

The tool generates the following output on your Desktop:

- **Individual Folders**: Each target image gets its own folder with split sections
- **Consolidated XML Report**: `consolidated_test_results.xml` containing:
  - Overall summary statistics
  - Individual test results for each image
  - Failed section details with similarity percentages
  - Pass/fail validation results

## XML Report Format

The generated XML report includes:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<consolidated_test_results>
    <summary>
        <total_images>3</total_images>
        <passed_images>2</passed_images>
        <failed_images>1</failed_images>
        <total_sections>1665</total_sections>
        <total_failed_sections>5</total_failed_sections>
        <threshold>99.95%</threshold>
    </summary>
    <test_results>
        <test_result>
            <file_name>image1</file_name>
            <validation_result>pass</validation_result>
            <total_sections>555</total_sections>
            <failed_sections>0</failed_sections>
        </test_result>
        <!-- More test results... -->
    </test_results>
</consolidated_test_results>
```

## Configuration

### Similarity Threshold

The default similarity threshold is 99.95%. Images with any section below this threshold will be marked as "FAIL". You can modify this in the code:

```python
# In compare_folders_for_consolidated_xml function
threshold=99.95  # Change this value as needed
```

### Output Directory

By default, all output files are saved to the Desktop. You can modify this in the code:

```python
# In __init__ method
self.output_dir = os.path.expanduser("~/Desktop")  # Change this path
```

## Technical Details

### Image Processing Pipeline

1. **Background Removal**: Uses contour detection and morphological operations
2. **Image Splitting**: Divides images into 50x50 pixel sections for detailed analysis
3. **Similarity Calculation**: Uses Hamming distance on binary representations
4. **Validation Logic**: Pass if all sections ≥ 99.95% similarity, Fail otherwise

### Dependencies

- **OpenCV**: Computer vision and image processing
- **Pillow (PIL)**: Image manipulation and format conversion
- **NumPy**: Numerical operations and array handling
- **Pandas**: Data manipulation (for legacy Excel support)
- **Tkinter**: GUI framework (included with Python)

## Troubleshooting

### Common Issues

1. **"No module named 'cv2'"**
   ```bash
   pip install opencv-python
   ```

2. **"No module named 'PIL'"**
   ```bash
   pip install pillow
   ```

3. **"No module named 'openpyxl'"**
   ```bash
   pip install openpyxl
   ```

4. **Images not loading**
   - Ensure images are in supported formats (JPG, PNG, BMP, TIFF)
   - Check file permissions
   - Verify image files are not corrupted

5. **Processing takes too long**
   - Large images may take longer to process
   - Consider resizing images before processing
   - Close other applications to free up memory

### Performance Tips

- Use images with consistent dimensions for best results
- Ensure good lighting and contrast in source images
- Process images in batches for large datasets
- Monitor system memory usage during processing

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request. For major changes, please open an issue first to discuss what you would like to change.

### Development Setup

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make your changes and test thoroughly
4. Commit your changes: `git commit -m 'Add some feature'`
5. Push to the branch: `git push origin feature-name`
6. Submit a pull request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Author

**Sam Huang** - [@sam831024](https://github.com/sam831024)

## Acknowledgments

- OpenCV community for computer vision tools
- Python community for excellent libraries
- Contributors and users who provide feedback

## Changelog

### Version 1.0.0
- Initial release
- Multi-image processing support
- Background removal functionality
- Image splitting and comparison
- XML report generation
- GUI interface with Tkinter

## Support

If you encounter any issues or have questions:

1. Check the [Troubleshooting](#troubleshooting) section
2. Search existing [Issues](https://github.com/sam831024/image-comparison-tool/issues)
3. Create a new issue with detailed information
4. Contact the author: [@sam831024](https://github.com/sam831024)

---

**Note**: This tool is designed for quality assurance and image validation workflows. Ensure you have appropriate permissions and backups before processing sensitive images.