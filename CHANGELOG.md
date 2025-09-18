# Changelog

All notable changes to the Image Comparison Tool will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Nothing yet

### Changed
- Nothing yet

### Deprecated
- Nothing yet

### Removed
- Nothing yet

### Fixed
- Nothing yet

### Security
- Nothing yet

## [1.0.0] - 2025-01-15

### Added
- Initial release of Image Comparison Tool
- Multi-image processing support for batch comparison
- Background removal functionality using computer vision
- Image splitting into sections for detailed analysis
- Hamming distance-based similarity calculation
- Pass/fail validation with configurable thresholds (default: 99.95%)
- Consolidated XML report generation
- User-friendly Tkinter GUI interface
- Support for multiple image formats (JPG, JPEG, PNG, BMP, TIFF)
- Progress tracking and status updates
- Detailed error handling and user feedback
- Comprehensive documentation and setup instructions

### Features
- **Multi-Image Processing**: Process multiple target images from a folder simultaneously
- **Background Removal**: Automatic background removal using OpenCV
- **Image Splitting**: Intelligent image segmentation into 50x50 pixel sections
- **Similarity Analysis**: Hamming distance calculation for precise comparison
- **Validation System**: Automated pass/fail determination based on similarity threshold
- **XML Reporting**: Consolidated XML reports with detailed results and statistics
- **GUI Interface**: Modern, intuitive interface built with Tkinter
- **Batch Processing**: Efficient processing of multiple images in sequence
- **Error Handling**: Comprehensive error handling with user-friendly messages
- **Progress Monitoring**: Real-time progress updates during processing

### Technical Details
- Built with Python 3.7+
- Uses OpenCV for computer vision operations
- Pillow (PIL) for image manipulation
- NumPy for numerical operations
- Tkinter for GUI framework
- XML output format for structured results

### Dependencies
- opencv-python >= 4.8.0
- numpy >= 1.24.0
- Pillow >= 10.0.0
- pandas >= 2.0.0
- openpyxl >= 3.1.0
- matplotlib >= 3.7.0 (optional)

### Installation
```bash
git clone https://github.com/sam831024/image-comparison-tool.git
cd image-comparison-tool
pip install -r requirements.txt
python simple_image_input_gui.py
```

### Usage
1. Select target images folder
2. Choose golden reference image
3. Run complete workflow
4. Review consolidated XML report

### Output
- Individual folders for each target image with split sections
- Consolidated XML report: `consolidated_test_results.xml`
- Detailed pass/fail results with similarity percentages
- Summary statistics and failed section details

---

## Version History

### Development Milestones

#### Phase 1: Core Functionality
- Basic image comparison implementation
- Single image processing
- Excel output format

#### Phase 2: Multi-Image Support
- Folder-based target image selection
- Batch processing capabilities
- Individual output files per image

#### Phase 3: XML Output
- XML report generation
- Pass/fail validation system
- Consolidated reporting

#### Phase 4: Production Ready
- Comprehensive documentation
- Error handling improvements
- User interface enhancements
- Setup and installation scripts

### Future Roadmap

#### Version 1.1.0 (Planned)
- [ ] Command-line interface option
- [ ] Configuration file support
- [ ] Advanced similarity metrics
- [ ] Batch processing optimization

#### Version 1.2.0 (Planned)
- [ ] Web-based interface
- [ ] API endpoints
- [ ] Database integration
- [ ] Advanced reporting features

#### Version 2.0.0 (Future)
- [ ] Machine learning integration
- [ ] Advanced image preprocessing
- [ ] Cloud deployment support
- [ ] Enterprise features

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for details on how to contribute to this project.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Author

**Sam Huang** - [@sam831024](https://github.com/sam831024)

---

*This changelog is maintained manually. For automated changelog generation, consider using tools like [conventional-changelog](https://github.com/conventional-changelog/conventional-changelog).*
