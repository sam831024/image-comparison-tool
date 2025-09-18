# Step 2: Background Removal GUI

## Overview
This is Step 2 of the image comparison tool. The GUI allows users to:
1. Input 2 images (target and golden)
2. Remove backgrounds from both images using the `remove_background` function
3. View before/after previews
4. Save processed images to desktop automatically

## Features

### ✅ **Image Selection**
- **Target Image**: Browse and select the target image
- **Golden Image**: Browse and select the golden image
- **File Support**: JPG, JPEG, PNG, BMP, TIFF formats
- **Real-time Previews**: Original images displayed immediately

### ✅ **Background Removal Processing**
- **One-Click Processing**: Single button to process both images
- **Threaded Processing**: Non-blocking background processing
- **Progress Indicator**: Visual progress bar during processing
- **Status Updates**: Real-time status messages

### ✅ **Enhanced User Interface**
- **4-Panel Preview**: Shows original and processed images side by side
- **Before/After Comparison**: Easy visual comparison
- **Automatic Output**: Saves to desktop with descriptive filenames
- **Error Handling**: Graceful error messages and recovery

### ✅ **Smart Status System**
- 🟢 **Green**: Ready to process or processing complete
- 🟠 **Orange**: Processing in progress or partial selection
- ⚪ **Gray**: No images selected

## How to Use

1. **Run the Application**:
   ```bash
   python step2_background_removal_gui.py
   ```

2. **Select Images**:
   - Click "Browse" for Target Image
   - Click "Browse" for Golden Image
   - See original images in top preview panels

3. **Process Images**:
   - Click "Remove Backgrounds" button
   - Watch progress bar and status updates
   - View processed images in bottom preview panels

4. **Check Results**:
   - Processed images automatically saved to Desktop
   - Filenames: `{original_name}_no_background.png`

## File Structure
```
Final GUI/
├── step2_background_removal_gui.py    # Step 2 GUI application
├── main_function.py                   # Contains remove_background function
├── README_Step2.md                   # This documentation
└── requirements.txt                  # Dependencies
```

## Output Files
The application creates these files on your Desktop:
- `{target_name}_no_background.png` - Target image with background removed
- `{golden_name}_no_background.png` - Golden image with background removed

## Technical Details

### **Background Removal Process**
- Uses `remove_background()` function from `main_function.py`
- Applies adaptive thresholding and contour detection
- Creates white background instead of transparent
- Maintains image quality and aspect ratio

### **Threading**
- Processing runs in background thread
- GUI remains responsive during processing
- Progress bar shows activity
- Status updates in real-time

### **Error Handling**
- Validates file existence before processing
- Graceful error messages for invalid files
- Automatic recovery from processing errors
- Clear user feedback throughout process

## Next Steps
This completes Step 2. The next steps will add:
- Image splitting functionality
- Hamming distance comparison
- Results display and analysis
- Export capabilities

## Requirements
- Python 3.7+
- tkinter (included with Python)
- PIL/Pillow for image handling
- opencv-python for image processing
- numpy for numerical operations