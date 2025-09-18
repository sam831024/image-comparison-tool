# Troubleshooting Guide

## Common Issues and Solutions

### 1. "ModuleNotFoundError: No module named 'PIL'"

**Problem**: PIL/Pillow is not installed for the correct Python version.

**Solution**:
```bash
# Install Pillow for the current Python version
python -m pip install Pillow

# Or if using conda
conda install pillow -y
```

**Verification**:
```bash
python -c "from PIL import Image, ImageTk; print('PIL working!')"
```

### 2. "Target image file does not exist"

**Problem**: File path validation is failing.

**Possible Causes**:
- File was moved or deleted after selection
- File path contains special characters
- File permissions issue

**Solutions**:
1. **Re-select the image**: Use the Browse button again
2. **Check file location**: Make sure the file hasn't been moved
3. **Check file permissions**: Ensure the file is readable
4. **Use simple file names**: Avoid special characters in filenames

**Debug Information**:
The GUI now prints debug information to the console:
- Selected file paths
- File existence status
- Processing steps

### 3. GUI Not Responding During Processing

**Problem**: GUI freezes during background removal.

**Solution**: This is normal behavior. The processing runs in a background thread, but the GUI may appear unresponsive. Wait for the process to complete.

**Indicators**:
- Progress bar shows activity
- Status messages update
- Button shows "Processing..."

### 4. "No such file or directory" Error

**Problem**: Output directory doesn't exist or can't be created.

**Solution**: The GUI automatically uses the Desktop. Make sure:
- Desktop folder exists
- You have write permissions to Desktop
- Desktop path is accessible

### 5. Image Preview Not Showing

**Problem**: Selected images don't appear in preview panels.

**Possible Causes**:
- Unsupported image format
- Corrupted image file
- PIL/Pillow not working properly

**Solutions**:
1. **Check image format**: Use JPG, PNG, BMP, or TIFF
2. **Try different image**: Test with a known good image
3. **Reinstall Pillow**: `python -m pip install --upgrade Pillow`

## Debug Mode

The GUI includes debug information that prints to the console:

```
Selected target image: /path/to/image.jpg
Target image exists: True
Checking target path: /path/to/image.jpg
Target path exists: True
```

## File Requirements

### Supported Formats:
- JPG/JPEG
- PNG
- BMP
- TIFF

### File Size:
- No specific size limit, but very large images may take longer to process

### File Location:
- Can be anywhere on your system
- Output files are automatically saved to Desktop

## Getting Help

If you encounter issues:

1. **Check the console output** for debug information
2. **Verify file paths** are correct and files exist
3. **Test with simple images** first
4. **Check Python and package versions**:
   ```bash
   python --version
   python -c "import PIL; print(PIL.__version__)"
   ```

## System Requirements

- Python 3.7+
- PIL/Pillow for image handling
- opencv-python for image processing
- tkinter (included with Python)
- Write access to Desktop folder