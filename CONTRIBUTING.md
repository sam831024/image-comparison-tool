# Contributing to Image Comparison Tool

Thank you for your interest in contributing to the Image Comparison Tool! This document provides guidelines and information for contributors.

## How to Contribute

### Reporting Issues

If you find a bug or have a feature request, please:

1. Check if the issue already exists in the [Issues](https://github.com/sam831024/image-comparison-tool/issues) section
2. Create a new issue with:
   - Clear, descriptive title
   - Detailed description of the problem or feature request
   - Steps to reproduce (for bugs)
   - Expected vs actual behavior
   - System information (OS, Python version, etc.)

### Submitting Changes

1. **Fork the repository** on GitHub
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/your-username/image-comparison-tool.git
   cd image-comparison-tool
   ```
3. **Create a feature branch**:
   ```bash
   git checkout -b feature/your-feature-name
   ```
4. **Make your changes** and test thoroughly
5. **Commit your changes**:
   ```bash
   git commit -m "Add: brief description of changes"
   ```
6. **Push to your fork**:
   ```bash
   git push origin feature/your-feature-name
   ```
7. **Create a Pull Request** on GitHub

## Development Setup

### Prerequisites

- Python 3.7 or higher
- Git
- pip

### Setup Development Environment

1. **Clone the repository**:
   ```bash
   git clone https://github.com/sam831024/image-comparison-tool.git
   cd image-comparison-tool
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   pip install -e .[dev]  # Install development dependencies
   ```

4. **Run the application**:
   ```bash
   python simple_image_input_gui.py
   ```

## Code Style Guidelines

### Python Code Style

- Follow [PEP 8](https://www.python.org/dev/peps/pep-0008/) style guidelines
- Use meaningful variable and function names
- Add docstrings for functions and classes
- Keep functions focused and reasonably sized
- Use type hints where appropriate

### Example Code Style

```python
def process_image_comparison(self, golden_sections_folder):
    """
    Process image comparison in background thread
    
    Args:
        golden_sections_folder (str): Path to golden image sections folder
    """
    try:
        # Implementation here
        pass
    except Exception as e:
        # Error handling
        pass
```

### GUI Guidelines

- Use consistent naming for UI elements
- Follow the existing color scheme and layout patterns
- Ensure the interface is responsive and user-friendly
- Add appropriate error messages and user feedback

## Testing

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=simple_image_input_gui

# Run specific test file
pytest tests/test_comparison.py
```

### Writing Tests

- Create test files in the `tests/` directory
- Use descriptive test names
- Test both success and failure cases
- Mock external dependencies when appropriate

### Example Test

```python
import pytest
from simple_image_input_gui import calculate_hamming_distance
import cv2
import numpy as np

def test_calculate_hamming_distance():
    """Test Hamming distance calculation"""
    # Create test images
    img1 = np.ones((100, 100, 3), dtype=np.uint8) * 255
    img2 = np.ones((100, 100, 3), dtype=np.uint8) * 255
    
    hamming_dist, similarity = calculate_hamming_distance(img1, img2)
    
    assert hamming_dist == 0
    assert similarity == 100.0
```

## Documentation

### Code Documentation

- Add docstrings to all public functions and classes
- Use clear, concise descriptions
- Include parameter and return value information
- Add examples for complex functions

### User Documentation

- Update README.md for user-facing changes
- Add screenshots for UI changes
- Update installation instructions if dependencies change
- Document new features and configuration options

## Pull Request Guidelines

### Before Submitting

- [ ] Code follows style guidelines
- [ ] Tests pass locally
- [ ] Documentation is updated
- [ ] No merge conflicts
- [ ] Commit messages are clear and descriptive

### Pull Request Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
- [ ] Tests pass locally
- [ ] Manual testing completed
- [ ] Screenshots added (if UI changes)

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] No new warnings or errors
```

## Release Process

### Version Numbering

We follow [Semantic Versioning](https://semver.org/):
- **MAJOR**: Incompatible API changes
- **MINOR**: New functionality in a backwards compatible manner
- **PATCH**: Backwards compatible bug fixes

### Release Checklist

- [ ] Update version in setup.py
- [ ] Update CHANGELOG.md
- [ ] Run full test suite
- [ ] Update documentation
- [ ] Create release tag
- [ ] Publish to PyPI (if applicable)

## Community Guidelines

### Code of Conduct

- Be respectful and inclusive
- Welcome newcomers and help them learn
- Focus on constructive feedback
- Respect different opinions and approaches

### Getting Help

- Check existing documentation and issues
- Ask questions in GitHub Discussions
- Join community conversations
- Help others when you can

## Recognition

Contributors will be recognized in:
- CONTRIBUTORS.md file
- Release notes
- Project documentation

Thank you for contributing to the Image Comparison Tool! 🎉
