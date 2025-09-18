# Step 1: Image Input GUI

## Overview
This is the first step in building the image comparison tool. The GUI allows users to input 2 images:
- **Target Image**: The image to be compared
- **Golden Image**: The reference image for comparison

## Features

### ✅ **Image Selection**
- **Target Image**: Browse and select the target image
- **Golden Image**: Browse and select the golden image
- **File Support**: JPG, JPEG, PNG, BMP, TIFF formats

### ✅ **User Interface**
- **Clean Design**: Modern, user-friendly interface
- **Image Previews**: Real-time preview of selected images
- **Status Updates**: Clear status messages showing selection progress
- **Responsive Layout**: Adapts to different window sizes

### ✅ **User Experience**
- **Visual Feedback**: Color-coded status messages
- **Image Thumbnails**: 200x200 pixel previews with aspect ratio maintained
- **Filename Display**: Shows selected image filenames
- **Error Handling**: Graceful error messages for invalid files

## How to Use

1. **Run the Application**:
   ```bash
   python simple_image_input_gui.py
   ```

2. **Select Target Image**:
   - Click "Browse" next to "Target Image"
   - Choose your target image file
   - Preview will appear automatically

3. **Select Golden Image**:
   - Click "Browse" next to "Golden Image"
   - Choose your golden image file
   - Preview will appear automatically

4. **Status Updates**:
   - Green checkmark: Both images selected
   - Orange warning: One image selected
   - Gray: No images selected

## File Structure
```
Final GUI/
├── simple_image_input_gui.py    # Main GUI application
├── README_Step1.md             # This documentation
└── requirements.txt            # Dependencies
```

## Next Steps
This completes Step 1. The next steps will add:
- Image processing functionality
- Background removal
- Image splitting
- Comparison algorithms
- Results display

## Requirements
- Python 3.7+
- tkinter (included with Python)
- PIL/Pillow for image handling