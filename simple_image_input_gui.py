import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk, ImageEnhance
import os
import shutil
import threading
import cv2
import numpy as np
import pandas as pd
# Functions will be integrated directly into this file

def remove_background(input_path, output_path=None, enhance=False):
    """
    Remove background from iPhone box image, keeping only the white boxes
    This version keeps BOTH left and right white boxes, not just the largest one
    
    Args:
        input_path (str): Path to input image
        output_path (str): Path to save output image (optional)
        enhance (bool): Whether to apply additional enhancement
    
    Returns:
        str: Path to the processed image
    """
    
    # Load the image
    image = cv2.imread(input_path)
    if image is None:
        raise ValueError(f"Could not load image from {input_path}")
    
    print(f"Processing image: {input_path}")
    print(f"Image shape: {image.shape}")
    
    # Convert to grayscale for better processing
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    
    # Apply Gaussian blur to reduce noise
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    
    # Use adaptive threshold to separate the white boxes from dark background
    thresh = cv2.adaptiveThreshold(
        blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
    )
    
    # Use Otsu's thresholding
    _, otsu_thresh = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    
    # Combine both methods for better results
    combined_thresh = cv2.bitwise_and(thresh, otsu_thresh)
    
    # Find contours to identify the white boxes
    contours, _ = cv2.findContours(combined_thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    print(f"Found {len(contours)} contours")
    
    # Create a mask for ALL significant contours (not just the largest)
    mask = np.zeros_like(gray)
    
    if contours:
        # Sort contours by area (largest first)
        contours_sorted = sorted(contours, key=cv2.contourArea, reverse=True)
        
        # Keep the top 2-3 largest contours (should be the left and right white boxes)
        significant_contours = []
        for i, contour in enumerate(contours_sorted[:3]):  # Take top 3 contours
            area = cv2.contourArea(contour)
            print(f"Contour {i+1} area: {area}")
            
            # Only keep contours that are reasonably large (filter out small noise)
            if area > 1000:  # Adjust this threshold based on your image size
                significant_contours.append(contour)
        
        print(f"Keeping {len(significant_contours)} significant contours")
        
        # Fill all significant contours in the mask
        cv2.fillPoly(mask, significant_contours, 255)
        
        # Apply morphological operations to clean up the mask
        kernel = np.ones((3, 3), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        
        # Create a 3-channel mask for the original image
        mask_3channel = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)
        
        # Apply the mask to the original image
        result = cv2.bitwise_and(image, mask_3channel)
        
        # Create transparent background
        result_rgba = cv2.cvtColor(result, cv2.COLOR_BGR2RGBA)
        result_rgba[:, :, 3] = mask  # Set alpha channel
        
        # Convert back to PIL Image for better handling
        pil_image = Image.fromarray(result_rgba, 'RGBA')
        
        # Create white background instead of transparent
        white_bg = Image.new('RGB', pil_image.size, (255, 255, 255))
        white_bg.paste(pil_image, mask=pil_image.split()[-1])
        
    else:
        print("No contours found. Using simple thresholding method.")
        # Fallback: Use simple thresholding
        _, simple_thresh = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
        mask_3channel = cv2.cvtColor(simple_thresh, cv2.COLOR_GRAY2BGR)
        result = cv2.bitwise_and(image, mask_3channel)
        white_bg = Image.fromarray(cv2.cvtColor(result, cv2.COLOR_BGR2RGB))
    
    # Apply enhancement if requested
    if enhance:
        print("Applying image enhancement...")
        # Enhance contrast
        enhancer = ImageEnhance.Contrast(white_bg)
        white_bg = enhancer.enhance(1.2)
        
        # Enhance sharpness
        enhancer = ImageEnhance.Sharpness(white_bg)
        white_bg = enhancer.enhance(1.1)
    
    # Save the result
    if output_path is None:
        base_name = os.path.splitext(input_path)[0]
        output_path = f"{base_name}_no_background.png"
    
    white_bg.save(output_path, 'PNG')
    print(f"Background removed! Saved to: {output_path}")
    
    return output_path

def split_image_by_pixels(image_path, output_path):
    """
    Split the image based on x/y pixel size
    """
    
    # Read the image
    img = cv2.imread(image_path)
    if img is None:
        print(f"Error: Could not read image from {image_path}")
        return None
    
    # Convert to RGB
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    
    # Get image dimensions
    height, width = img_rgb.shape[:2]
    print(f"Image dimensions: {width} x {height} pixels")
    
    # Create output folder for split images
    output_folder = output_path.replace('.png', '_sections')
    print(f"Creating output folder: {output_folder}")
    
    # Create output folder for split images (with exist_ok=True to handle existing folders)
    try:
        os.makedirs(output_folder, exist_ok=True)
        if os.path.exists(output_folder):
            print(f"Output folder ready: {output_folder}")
        else:
            print(f"Created output folder: {output_folder}")
    except Exception as e:
        print(f"Error with folder {output_folder}: {e}")
        raise Exception(f"Failed to create/access output folder: {output_folder}")
    
    # Split the image into sections based on pixel coordinates
    split_count = split_image_sections(img_rgb, output_folder, width, height)
    
    return split_count

def split_image_sections(img_rgb, output_path, width, height):
    """
    Split the image into 300 smaller areas based on pixel coordinates
    """
    split_count = 0
    
    # Calculate grid size to create 300 sections
    target_sections = 300
    
    # Calculate optimal grid dimensions
    aspect_ratio = width / height
    
    # Try different grid sizes to get close to 300 sections
    for grid_y in range(15, 25):  # Try different number of rows
        grid_x = int(grid_y * aspect_ratio)
        total_sections = grid_x * grid_y
        
        if total_sections >= target_sections:
            break
    
    # Calculate section dimensions
    section_width = width // grid_x
    section_height = height // grid_y
    
    print(f"Creating {grid_x} x {grid_y} grid = {grid_x * grid_y} sections (target: 300)")
    print(f"Each section size: {section_width} x {section_height} pixels")
    
    # Create all sections
    for row in range(grid_y):
        for col in range(grid_x):
            split_count += 1
            
            # Calculate section coordinates
            x_start = col * section_width
            y_start = row * section_height
            x_end = min(width, (col + 1) * section_width)
            y_end = min(height, (row + 1) * section_height)
            
            # Extract section
            section = img_rgb[y_start:y_end, x_start:x_end]
            
            # Save section in the output folder
            section_filename = f'section_{split_count:03d}.png'
            section_path = os.path.join(output_path, section_filename)
            section_pil = Image.fromarray(section, 'RGB')
            section_pil.save(section_path)
            
            # Print progress every 25 sections (since we have more sections now)
            if split_count % 25 == 0 or split_count <= 5:
                print(f"Section {split_count:03d} saved as: {section_path}")
                print(f"  Coordinates: x={x_start}, y={y_start}, width={x_end-x_start}, height={y_end-y_start}")
    
    print(f"Total sections created: {split_count}")
    return split_count

def calculate_hamming_distance(img1, img2):
    """
    Calculate Hamming distance between two images
    """
    # Convert images to grayscale if they are not already
    if len(img1.shape) == 3:
        img1 = cv2.cvtColor(img1, cv2.COLOR_BGR2GRAY)
    if len(img2.shape) == 3:
        img2 = cv2.cvtColor(img2, cv2.COLOR_BGR2GRAY)
    
    # Resize images to the same size if they are different
    if img1.shape != img2.shape:
        img2 = cv2.resize(img2, (img1.shape[1], img1.shape[0]))
    
    # Convert to binary using threshold
    _, binary1 = cv2.threshold(img1, 127, 255, cv2.THRESH_BINARY)
    _, binary2 = cv2.threshold(img2, 127, 255, cv2.THRESH_BINARY)
    
    # Calculate Hamming distance
    hamming_dist = np.sum(binary1 != binary2)
    
    # Calculate similarity percentage (lower distance = higher similarity)
    total_pixels = binary1.size
    similarity_percentage = ((total_pixels - hamming_dist) / total_pixels) * 100
    
    return hamming_dist, similarity_percentage

def compare_folders_for_consolidated_xml(folder1_path, folder2_path, threshold=99.95):
    """
    Compare images from two folders and return result data for consolidated XML (no individual XML files)
    """
    
    # Check if folders exist
    if not os.path.exists(folder1_path):
        print(f"Error: Folder {folder1_path} does not exist")
        return None
    
    if not os.path.exists(folder2_path):
        print(f"Error: Folder {folder2_path} does not exist")
        return None
    
    # Get list of files in both folders
    files1 = [f for f in os.listdir(folder1_path) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
    files2 = [f for f in os.listdir(folder2_path) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
    
    # Sort files to ensure consistent comparison
    files1.sort()
    files2.sort()
    
    print(f"Found {len(files1)} images in folder 1")
    print(f"Found {len(files2)} images in folder 2")
    
    # Find common files
    common_files = list(set(files1) & set(files2))
    common_files.sort()
    
    print(f"Found {len(common_files)} common files to compare")
    
    if len(common_files) == 0:
        print("No common files found between the two folders")
        return None
    
    # Initialize results list
    results = []
    failed_sections = []
    
    # Compare each common file
    for i, filename in enumerate(common_files):
        print(f"Comparing {i+1}/{len(common_files)}: {filename}")
        
        # Load images
        img1_path = os.path.join(folder1_path, filename)
        img2_path = os.path.join(folder2_path, filename)
        
        try:
            img1 = cv2.imread(img1_path)
            img2 = cv2.imread(img2_path)
            
            if img1 is None or img2 is None:
                print(f"  Warning: Could not load one or both images for {filename}")
                continue
            
            # Calculate Hamming distance and similarity
            hamming_dist, similarity_percentage = calculate_hamming_distance(img1, img2)
            
            # Store results
            result = {
                'Filename': filename,
                'Hamming_Distance': hamming_dist,
                'Similarity_Percentage': round(similarity_percentage, 2)
            }
            results.append(result)
            
            # Check if this section fails the threshold
            if similarity_percentage < threshold:
                failed_sections.append({
                    'filename': filename,
                    'similarity': round(similarity_percentage, 2)
                })
            
            print(f"  Hamming Distance: {hamming_dist}")
            print(f"  Similarity: {similarity_percentage:.2f}%")
            
        except Exception as e:
            print(f"  Error processing {filename}: {str(e)}")
            continue
    
    if len(results) == 0:
        print("No successful comparisons completed")
        return None
    
    # Determine pass/fail result
    validation_result = "pass" if len(failed_sections) == 0 else "fail"
    
    # Get the filename (extract from folder path)
    file_name = os.path.basename(folder1_path).replace('_no_background_sections', '')
    
    print(f"Validation result: {validation_result.upper()}")
    print(f"Total comparisons: {len(results)}")
    if failed_sections:
        print(f"Failed sections: {len(failed_sections)}")
        for section in failed_sections[:5]:  # Show first 5 failed sections
            print(f"  - {section['filename']}: {section['similarity']}%")
    
    return {
        'file_name': file_name,
        'validation_result': validation_result,
        'total_comparisons': len(results),
        'failed_sections': failed_sections,
        'all_results': results
    }

def generate_xml_result(file_name, validation_result, results, failed_sections, threshold):
    """
    Generate XML content for test results
    """
    xml_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<test_result>
    <file_name>{file_name}</file_name>
    <validation_result>{validation_result}</validation_result>
    <threshold>{threshold}%</threshold>
    <total_sections>{len(results)}</total_sections>
    <failed_sections>{len(failed_sections)}</failed_sections>
"""
    
    if failed_sections:
        xml_content += "    <failed_section_details>\n"
        for section in failed_sections:
            xml_content += f"        <section>\n"
            xml_content += f"            <filename>{section['filename']}</filename>\n"
            xml_content += f"            <similarity>{section['similarity']}%</similarity>\n"
            xml_content += f"        </section>\n"
        xml_content += "    </failed_section_details>\n"
    
    xml_content += "</test_result>"
    
    return xml_content

class SimpleImageInputGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Image Processing Tool")
        self.root.geometry("1000x800")
        self.root.configure(bg='#f0f0f0')
        
        # Variables to store file paths
        self.target_folder_path = tk.StringVar()  # For display only
        self.actual_target_folder_path = ""  # Store actual folder path
        self.golden_image_path = tk.StringVar()
        self.output_dir = os.path.expanduser("~/Desktop")  # Fixed to desktop
        
        # Variables to store processed image paths
        self.target_images_list = []  # List to store all target images
        self.golden_no_bg_path = None
        
        self.setup_ui()
        
    def setup_ui(self):
        # Main title
        title_label = tk.Label(self.root, text="Image Processing Tool", 
                              font=("Arial", 24, "bold"), bg='#f0f0f0')
        title_label.pack(pady=15)
        
        # Subtitle
        subtitle_label = tk.Label(self.root, text="Select Images and Remove Backgrounds", 
                                 font=("Arial", 14), bg='#f0f0f0', fg='#666666')
        subtitle_label.pack(pady=5)
        
        # Create main frame
        main_frame = tk.Frame(self.root, bg='#f0f0f0')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=15)
        
        # Input section
        self.create_input_section(main_frame)
        
        # Complete workflow section
        self.create_complete_workflow_section(main_frame)
        
        # Processing section
        self.create_processing_section(main_frame)
        
        # Image splitting section
        self.create_splitting_section(main_frame)
        
        # Image comparison section
        self.create_comparison_section(main_frame)
        
        # Preview section
        self.create_preview_section(main_frame)
        
        # Status section
        self.create_status_section(main_frame)
        
    def create_input_section(self, parent):
        # Input frame
        input_frame = tk.LabelFrame(parent, text="Image Selection", 
                                   font=("Arial", 14, "bold"), bg='#f0f0f0')
        input_frame.pack(fill=tk.X, pady=20)
        
        # Target folder input
        target_frame = tk.Frame(input_frame, bg='#f0f0f0')
        target_frame.pack(fill=tk.X, padx=20, pady=15)
        
        tk.Label(target_frame, text="Target Images Folder:", 
                font=("Arial", 12, "bold"), bg='#f0f0f0').pack(anchor=tk.W)
        
        target_input_frame = tk.Frame(target_frame, bg='#f0f0f0')
        target_input_frame.pack(fill=tk.X, pady=5)
        
        self.target_entry = tk.Entry(target_input_frame, textvariable=self.target_folder_path, 
                                   width=60, font=("Arial", 10), state='readonly')
        self.target_entry.pack(side=tk.LEFT, padx=(0, 10))
        
        self.target_browse_btn = tk.Button(target_input_frame, text="Browse Folder", 
                                          command=self.browse_target_folder,
                                          bg='#4CAF50', fg='white', font=("Arial", 10, "bold"),
                                          width=12, height=1)
        self.target_browse_btn.pack(side=tk.LEFT)
        
        # Golden image input
        golden_frame = tk.Frame(input_frame, bg='#f0f0f0')
        golden_frame.pack(fill=tk.X, padx=20, pady=15)
        
        tk.Label(golden_frame, text="Golden Image:", 
                font=("Arial", 12, "bold"), bg='#f0f0f0').pack(anchor=tk.W)
        
        golden_input_frame = tk.Frame(golden_frame, bg='#f0f0f0')
        golden_input_frame.pack(fill=tk.X, pady=5)
        
        self.golden_entry = tk.Entry(golden_input_frame, textvariable=self.golden_image_path, 
                                   width=60, font=("Arial", 10), state='readonly')
        self.golden_entry.pack(side=tk.LEFT, padx=(0, 10))
        
        self.golden_browse_btn = tk.Button(golden_input_frame, text="Browse", 
                                          command=self.browse_golden_image,
                                          bg='#2196F3', fg='white', font=("Arial", 10, "bold"),
                                          width=10, height=1)
        self.golden_browse_btn.pack(side=tk.LEFT)
        
        # Output location info
        output_frame = tk.Frame(input_frame, bg='#f0f0f0')
        output_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(output_frame, text="Output Location:", 
                font=("Arial", 12, "bold"), bg='#f0f0f0').pack(anchor=tk.W)
        tk.Label(output_frame, text="Desktop (Automatic)", 
                font=("Arial", 10), bg='#f0f0f0', fg='#666666').pack(anchor=tk.W, pady=2)
        
    def create_complete_workflow_section(self, parent):
        """Create the complete workflow section with single Process button"""
        # Complete workflow frame
        workflow_frame = tk.LabelFrame(parent, text="Complete Workflow", 
                                      font=("Arial", 14, "bold"), bg='#f0f0f0')
        workflow_frame.pack(fill=tk.X, pady=15)
        
        # Description
        desc_label = tk.Label(workflow_frame, 
                             text="Run the complete workflow: Background Removal → Image Splitting → Comparison",
                             font=("Arial", 10), bg='#f0f0f0', fg='#666')
        desc_label.pack(pady=5)
        
        # Process All button
        self.process_all_btn = tk.Button(workflow_frame, text="🚀 Process All", 
                                        command=self.start_complete_workflow,
                                        bg='#4CAF50', fg='white', font=("Arial", 14, "bold"),
                                        height=2, state='disabled')
        self.process_all_btn.pack(pady=15)
        
        # Progress bar for complete workflow
        self.workflow_progress = ttk.Progressbar(workflow_frame, mode='indeterminate')
        self.workflow_progress.pack(fill=tk.X, padx=20, pady=5)
        
    def create_processing_section(self, parent):
        # Processing frame
        processing_frame = tk.LabelFrame(parent, text="Background Removal", 
                                        font=("Arial", 14, "bold"), bg='#f0f0f0')
        processing_frame.pack(fill=tk.X, pady=15)
        
        # Process button
        self.process_btn = tk.Button(processing_frame, text="Remove Backgrounds", 
                                   command=self.start_background_removal,
                                   bg='#FF9800', fg='white', font=("Arial", 12, "bold"),
                                   height=2, state='disabled')
        self.process_btn.pack(pady=15)
        
        # Progress bar
        self.progress = ttk.Progressbar(processing_frame, mode='indeterminate')
        self.progress.pack(fill=tk.X, padx=20, pady=5)
        
    def create_splitting_section(self, parent):
        # Image splitting frame
        splitting_frame = tk.LabelFrame(parent, text="Image Splitting", 
                                       font=("Arial", 14, "bold"), bg='#f0f0f0')
        splitting_frame.pack(fill=tk.X, pady=15)
        
        # Split button
        self.split_btn = tk.Button(splitting_frame, text="Split Images into Sections", 
                                  command=self.start_image_splitting,
                                  bg='#4CAF50', fg='white', font=("Arial", 12, "bold"),
                                  height=2, state='disabled')
        self.split_btn.pack(pady=15)
        
        # Split progress bar
        self.split_progress = ttk.Progressbar(splitting_frame, mode='indeterminate')
        self.split_progress.pack(fill=tk.X, padx=20, pady=5)
        
    def create_comparison_section(self, parent):
        # Image comparison frame
        comparison_frame = tk.LabelFrame(parent, text="Image Comparison", 
                                        font=("Arial", 14, "bold"), bg='#f0f0f0')
        comparison_frame.pack(fill=tk.X, pady=15)
        
        # Compare button
        self.compare_btn = tk.Button(comparison_frame, text="Compare Split Images", 
                                    command=self.start_image_comparison,
                                    bg='#2196F3', fg='white', font=("Arial", 12, "bold"),
                                    height=2, state='disabled')
        self.compare_btn.pack(pady=15)
        
        # Compare progress bar
        self.compare_progress = ttk.Progressbar(comparison_frame, mode='indeterminate')
        self.compare_progress.pack(fill=tk.X, padx=20, pady=5)
        
    def create_preview_section(self, parent):
        # Preview frame
        preview_frame = tk.LabelFrame(parent, text="Image Previews", 
                                     font=("Arial", 14, "bold"), bg='#f0f0f0')
        preview_frame.pack(fill=tk.BOTH, expand=True, pady=15)
        
        # Create container for all previews
        preview_container = tk.Frame(preview_frame, bg='#f0f0f0')
        preview_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)
        
        # Original images row
        original_row = tk.Frame(preview_container, bg='#f0f0f0')
        original_row.pack(fill=tk.X, pady=(0, 10))
        
        # Target original
        target_original_frame = tk.LabelFrame(original_row, text="Target (Original)", 
                                            font=("Arial", 10, "bold"), bg='#f0f0f0')
        target_original_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        self.target_original_label = tk.Label(target_original_frame, text="No image selected", 
                                            bg='white', width=20, height=8, 
                                            font=("Arial", 9), fg='#999999')
        self.target_original_label.pack(padx=8, pady=8)
        
        # Golden original
        golden_original_frame = tk.LabelFrame(original_row, text="Golden (Original)", 
                                            font=("Arial", 10, "bold"), bg='#f0f0f0')
        golden_original_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))
        
        self.golden_original_label = tk.Label(golden_original_frame, text="No image selected", 
                                            bg='white', width=20, height=8, 
                                            font=("Arial", 9), fg='#999999')
        self.golden_original_label.pack(padx=8, pady=8)
        
        # Processed images row
        processed_row = tk.Frame(preview_container, bg='#f0f0f0')
        processed_row.pack(fill=tk.X, pady=(10, 0))
        
        # Target processed
        target_processed_frame = tk.LabelFrame(processed_row, text="Target (No Background)", 
                                             font=("Arial", 10, "bold"), bg='#f0f0f0')
        target_processed_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        self.target_processed_label = tk.Label(target_processed_frame, text="Not processed yet", 
                                             bg='white', width=20, height=8, 
                                             font=("Arial", 9), fg='#999999')
        self.target_processed_label.pack(padx=8, pady=8)
        
        # Golden processed
        golden_processed_frame = tk.LabelFrame(processed_row, text="Golden (No Background)", 
                                             font=("Arial", 10, "bold"), bg='#f0f0f0')
        golden_processed_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))
        
        self.golden_processed_label = tk.Label(golden_processed_frame, text="Not processed yet", 
                                             bg='white', width=20, height=8, 
                                             font=("Arial", 9), fg='#999999')
        self.golden_processed_label.pack(padx=8, pady=8)
        
    def create_status_section(self, parent):
        # Status frame
        status_frame = tk.Frame(parent, bg='#f0f0f0')
        status_frame.pack(fill=tk.X, pady=10)
        
        # Status label
        self.status_label = tk.Label(status_frame, text="Ready - Please select both images", 
                                   font=("Arial", 11), bg='#f0f0f0', fg='#666666')
        self.status_label.pack()
        
        # Info label
        info_label = tk.Label(status_frame, 
                             text="Processed images will be saved to Desktop automatically", 
                             font=("Arial", 9), bg='#f0f0f0', fg='#999999')
        info_label.pack(pady=3)
        
    def browse_target_folder(self):
        """Browse for target images folder"""
        folder_path = filedialog.askdirectory(
            title="Select Target Images Folder"
        )
        if folder_path:
            # Get list of image files in the folder
            image_files = []
            valid_extensions = ('.jpg', '.jpeg', '.png', '.bmp', '.tiff')
            
            for file in os.listdir(folder_path):
                if file.lower().endswith(valid_extensions):
                    image_files.append(os.path.join(folder_path, file))
            
            if not image_files:
                messagebox.showwarning("No Images Found", 
                                     "No image files found in the selected folder.\n"
                                     "Please select a folder containing image files (.jpg, .jpeg, .png, .bmp, .tiff)")
                return
            
            # Store the folder path and image list
            self.actual_target_folder_path = folder_path  # Store actual path
            self.target_images_list = image_files
            
            # Update the entry to show folder name and count
            folder_name = os.path.basename(folder_path)
            self.target_folder_path.set(f"{folder_name} ({len(image_files)} images)")
            
            # Show first image as preview
            if image_files:
                self.load_image_preview(image_files[0], self.target_original_label, "target")
            
            self.update_status()
            
    def browse_golden_image(self):
        """Browse for golden image"""
        filename = filedialog.askopenfilename(
            title="Select Golden Image",
            filetypes=[
                ("Image files", "*.jpg *.jpeg *.png *.bmp *.tiff"),
                ("JPEG files", "*.jpg *.jpeg"),
                ("PNG files", "*.png"),
                ("All files", "*.*")
            ]
        )
        if filename:
            self.load_image_preview(filename, self.golden_original_label, "golden")
            self.update_status()
            
    def load_image_preview(self, image_path, label, image_type):
        """Load and display image preview"""
        try:
            # Load and resize image for preview
            image = Image.open(image_path)
            
            # Calculate new size maintaining aspect ratio
            max_size = (150, 150)
            image.thumbnail(max_size, Image.Resampling.LANCZOS)
            
            # Convert to PhotoImage
            photo = ImageTk.PhotoImage(image)
            
            # Update the label
            label.configure(image=photo, text="")
            label.image = photo  # Keep a reference to prevent garbage collection
            
            # Update entry field to show filename (but keep full path in variable)
            filename = os.path.basename(image_path)
            if image_type == "target":
                # For target, we don't update the entry here since it's handled in browse_target_folder
                # Just show the preview image
                pass
            elif image_type == "golden":
                self.golden_entry.configure(state='normal')
                self.golden_entry.delete(0, tk.END)
                self.golden_entry.insert(0, filename)
                self.golden_entry.configure(state='readonly')
                # Make sure the full path is stored in the StringVar
                self.golden_image_path.set(image_path)
            # For "processed" type, don't update the path variables - just show the preview
                
        except Exception as e:
            messagebox.showerror("Error", f"Could not load image preview: {str(e)}")
            
    def update_status(self):
        """Update status based on selected images"""
        target_selected = bool(self.actual_target_folder_path) and len(self.target_images_list) > 0
        golden_selected = bool(self.golden_image_path.get())
        
        if target_selected and golden_selected:
            self.status_label.configure(text=f"✅ Target folder ({len(self.target_images_list)} images) and golden image selected - Ready to process!", 
                                      fg='#4CAF50')
            self.process_btn.configure(state='normal')
            self.process_all_btn.configure(state='normal')
        elif target_selected:
            self.status_label.configure(text="⚠️ Target folder selected - Please select golden image", 
                                      fg='#FF9800')
            self.process_btn.configure(state='disabled')
            self.process_all_btn.configure(state='disabled')
        elif golden_selected:
            self.status_label.configure(text="⚠️ Golden image selected - Please select target folder", 
                                      fg='#FF9800')
            self.process_btn.configure(state='disabled')
            self.process_all_btn.configure(state='disabled')
        else:
            self.status_label.configure(text="Ready - Please select target folder and golden image", 
                                      fg='#666666')
            self.process_btn.configure(state='disabled')
            self.process_all_btn.configure(state='disabled')
            
    def start_background_removal(self):
        """Start background removal process"""
        # Validate inputs
        target_folder = self.actual_target_folder_path
        golden_path = self.golden_image_path.get()
        
        if not target_folder or not golden_path:
            messagebox.showerror("Error", "Please select both target folder and golden image")
            return
        
        if len(self.target_images_list) == 0:
            messagebox.showerror("Error", "No valid images found in target folder")
            return
        
        # Validate file paths
        if not os.path.isdir(target_folder):
            messagebox.showerror("Error", f"Target path is not a valid folder:\n{target_folder}")
            return
            
        if not os.path.isfile(golden_path):
            messagebox.showerror("Error", f"Golden path is not a valid file:\n{golden_path}")
            return
            
        # Check file extensions for golden image
        valid_extensions = ('.jpg', '.jpeg', '.png', '.bmp', '.tiff')
        if not golden_path.lower().endswith(valid_extensions):
            messagebox.showerror("Error", f"Golden file is not a supported image format:\n{golden_path}")
            return
            
        # Disable process button and start progress
        self.process_btn.configure(state='disabled', text="Processing...")
        self.progress.start()
        self.status_label.configure(text="Processing images...", fg='#FF9800')
        
        # Run processing in separate thread
        thread = threading.Thread(target=self.process_background_removal)
        thread.daemon = True
        thread.start()
        
    def process_background_removal(self):
        """Process background removal in background thread"""
        try:
            # Get the golden image path
            golden_input_path = self.golden_image_path.get()
            golden_base = os.path.splitext(os.path.basename(golden_input_path))[0]
            
            print(f"DEBUG: Golden input path: {golden_input_path}")
            print(f"DEBUG: Golden base name: {golden_base}")
            
            # Step 1: Remove background from golden image (only once)
            self.update_status_thread("Removing background from golden image...")
            self.golden_no_bg_path = os.path.join(self.output_dir, f"{golden_base}_no_background.png")
            print(f"DEBUG: Golden output path: {self.golden_no_bg_path}")
            remove_background(golden_input_path, self.golden_no_bg_path)
            
            # Update golden processed preview
            self.root.after(0, lambda: self.load_image_preview(self.golden_no_bg_path, 
                                                             self.golden_processed_label, "processed"))
            
            # Step 2: Process all target images
            self.target_no_bg_paths = []  # Store all processed target image paths
            
            for i, target_input_path in enumerate(self.target_images_list):
                target_base = os.path.splitext(os.path.basename(target_input_path))[0]
                self.update_status_thread(f"Processing target image {i+1}/{len(self.target_images_list)}: {target_base}")
                
                print(f"DEBUG: Processing target image {i+1}: {target_input_path}")
                print(f"DEBUG: Target base name: {target_base}")
                
                # Remove background from target image
                target_no_bg_path = os.path.join(self.output_dir, f"{target_base}_no_background.png")
                print(f"DEBUG: Target output path: {target_no_bg_path}")
                remove_background(target_input_path, target_no_bg_path)
                
                self.target_no_bg_paths.append(target_no_bg_path)
                
                # Update target processed preview with the first processed image
                if i == 0:
                    self.root.after(0, lambda: self.load_image_preview(target_no_bg_path, 
                                                                     self.target_processed_label, "processed"))
            
            # Step 3: Complete
            self.update_status_thread("Background removal complete!")
            
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Processing Error", 
                                                          f"An error occurred during background removal: {str(e)}"))
            self.update_status_thread("Background removal failed")
        finally:
            self.root.after(0, self.processing_complete)
            
    def update_status_thread(self, message):
        """Update status label from worker thread"""
        self.root.after(0, lambda: self.status_label.configure(text=message, fg='#FF9800'))
        
    def processing_complete(self):
        """Called when processing is complete"""
        self.progress.stop()
        self.process_btn.configure(state='normal', text="Remove Backgrounds")
        self.split_btn.configure(state='normal')  # Enable split button
        self.status_label.configure(text="✅ Background removal complete! Ready to split images.", fg='#4CAF50')
        
    def start_image_splitting(self):
        """Start image splitting process"""
        # Check if background removal files exist
        if not hasattr(self, 'target_no_bg_paths') or not self.target_no_bg_paths or not self.golden_no_bg_path:
            messagebox.showerror("Error", "Please complete background removal first")
            return
            
        # Check if all target background removal files exist
        for target_path in self.target_no_bg_paths:
            if not os.path.exists(target_path):
                messagebox.showerror("Error", f"Target background removal file not found:\n{target_path}")
                return
            
        if not os.path.exists(self.golden_no_bg_path):
            messagebox.showerror("Error", f"Golden background removal file not found:\n{self.golden_no_bg_path}")
            return
            
        # Disable split button and start progress
        self.split_btn.configure(state='disabled', text="Splitting Images...")
        self.split_progress.start()
        self.status_label.configure(text="Splitting images into sections...", fg='#FF9800')
        
        # Run splitting in separate thread
        thread = threading.Thread(target=self.process_image_splitting)
        thread.daemon = True
        thread.start()
        
    def process_image_splitting(self):
        """Process image splitting in background thread"""
        try:
            # Get golden base name for folder creation
            golden_base = os.path.splitext(os.path.basename(self.golden_image_path.get()))[0]
            print(f"DEBUG: Golden base name for folder: {golden_base}")
            
            # Create golden folder path on desktop
            golden_folder = os.path.join(self.output_dir, golden_base)
            print(f"DEBUG: Golden folder path: {golden_folder}")
            
            # Step 1: Split golden image (only once)
            self.update_status_thread("Splitting golden image...")
            # Create the golden folder first
            os.makedirs(golden_folder, exist_ok=True)
            # Copy the background-removed image to the golden folder
            golden_split_path = os.path.join(golden_folder, f"{golden_base}_no_background.png")
            shutil.copy2(self.golden_no_bg_path, golden_split_path)
            # Now split the image (pass the file path, not folder path)
            split_count_golden = split_image_by_pixels(golden_split_path, golden_split_path)
            print(f"DEBUG: Golden image split into {split_count_golden} sections")
            
            # Step 2: Split all target images
            self.target_folders = []  # Store all target folder paths
            print(f"DEBUG: Total target images to split: {len(self.target_no_bg_paths)}")
            
            for i, target_no_bg_path in enumerate(self.target_no_bg_paths):
                target_base = os.path.splitext(os.path.basename(target_no_bg_path))[0].replace('_no_background', '')
                self.update_status_thread(f"Splitting target image {i+1}/{len(self.target_no_bg_paths)}: {target_base}")
                
                print(f"DEBUG: Processing target image {i+1}: {target_base}")
                print(f"DEBUG: Target base name for folder: {target_base}")
                
                # Create folder path on desktop
                target_folder = os.path.join(self.output_dir, target_base)
                print(f"DEBUG: Target folder path: {target_folder}")
                
                # Create the target folder first
                os.makedirs(target_folder, exist_ok=True)
                # Copy the background-removed image to the target folder
                target_split_path = os.path.join(target_folder, f"{target_base}_no_background.png")
                shutil.copy2(target_no_bg_path, target_split_path)
                # Now split the image (pass the file path, not folder path)
                print(f"DEBUG: About to call split_image_by_pixels with:")
                print(f"  Input: {target_split_path}")
                print(f"  Output: {target_split_path}")
                split_count_target = split_image_by_pixels(target_split_path, target_split_path)
                print(f"DEBUG: Target image split into {split_count_target} sections")
                
                self.target_folders.append(target_folder)
                print(f"DEBUG: Added target folder to list: {target_folder}")
                
                # Check if sections folder was created
                expected_sections_folder = target_split_path.replace('.png', '_sections')
                print(f"DEBUG: Expected sections folder: {expected_sections_folder}")
                print(f"DEBUG: Sections folder exists: {os.path.exists(expected_sections_folder)}")
                if os.path.exists(expected_sections_folder):
                    files = os.listdir(expected_sections_folder)
                    print(f"DEBUG: Files in sections folder: {len(files)}")
                    if files:
                        print(f"DEBUG: First few files: {files[:3]}")
            
            # Step 3: Complete
            self.update_status_thread("Image splitting complete!")
            
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Splitting Error", 
                                                          f"An error occurred during image splitting: {str(e)}"))
            self.update_status_thread("Image splitting failed")
        finally:
            self.root.after(0, self.splitting_complete)
            
    def splitting_complete(self):
        """Called when splitting is complete"""
        self.split_progress.stop()
        self.split_btn.configure(state='normal', text="Split Images into Sections")
        self.compare_btn.configure(state='normal')  # Enable compare button
        self.status_label.configure(text="✅ Image splitting complete! Ready to compare images.", fg='#4CAF50')
        
    def start_image_comparison(self):
        """Start image comparison process"""
        # Check if target folders exist
        if not hasattr(self, 'target_folders') or not self.target_folders:
            messagebox.showerror("Error", "Please complete image splitting first")
            return
        
        # Get golden base name for folder paths
        golden_base = os.path.splitext(os.path.basename(self.golden_image_path.get()))[0]
        golden_sections_folder = os.path.join(self.output_dir, golden_base, f"{golden_base}_no_background_sections")
        
        print(f"DEBUG: Golden sections folder: {golden_sections_folder}")
        
        # Check if golden sections folder exists
        if not os.path.exists(golden_sections_folder):
            messagebox.showerror("Error", f"Golden sections folder not found:\n{golden_sections_folder}")
            return
        
        # Check if all target sections folders exist
        for target_folder in self.target_folders:
            target_base = os.path.basename(target_folder)
            target_sections_folder = os.path.join(target_folder, f"{target_base}_no_background_sections")
            if not os.path.exists(target_sections_folder):
                messagebox.showerror("Error", f"Target sections folder not found:\n{target_sections_folder}")
                return
            
        # Disable compare button and start progress
        self.compare_btn.configure(state='disabled', text="Comparing Images...")
        self.compare_progress.start()
        self.status_label.configure(text="Comparing split images...", fg='#FF9800')
        
        # Run comparison in separate thread
        thread = threading.Thread(target=self.process_image_comparison, 
                                 args=(golden_sections_folder,))
        thread.daemon = True
        thread.start()
        
    def process_image_comparison(self, golden_sections_folder):
        """Process image comparison in background thread"""
        try:
            all_results = []  # Store results from all comparisons
            
            # Compare each target image with the golden image
            print(f"DEBUG: Total target folders to compare: {len(self.target_folders)}")
            for i, target_folder in enumerate(self.target_folders):
                target_base = os.path.basename(target_folder)
                target_sections_folder = os.path.join(target_folder, f"{target_base}_no_background_sections")
                
                self.update_status_thread(f"Comparing target image {i+1}/{len(self.target_folders)}: {target_base}")
                
                # Check if target sections folder exists
                if not os.path.exists(target_sections_folder):
                    print(f"ERROR: Target sections folder does not exist: {target_sections_folder}")
                    continue
                
                print(f"DEBUG: Starting comparison between:")
                print(f"  Target folder: {target_sections_folder}")
                print(f"  Golden folder: {golden_sections_folder}")
                
                # Run the comparison without individual XML files
                result = compare_folders_for_consolidated_xml(target_sections_folder, golden_sections_folder)
                
                if result is not None:
                    all_results.append({
                        'target_name': target_base,
                        'validation_result': result['validation_result'],
                        'total_comparisons': result['total_comparisons'],
                        'failed_sections': result['failed_sections'],
                        'target_folder': target_sections_folder
                    })
                    
                    print(f"DEBUG: Comparison completed for {target_base}")
                    print(f"  Validation result: {result['validation_result'].upper()}")
                    print(f"  Total comparisons: {result['total_comparisons']}")
                    print(f"  Failed sections: {len(result['failed_sections'])}")
                else:
                    print(f"ERROR: Comparison failed for {target_base} - no result returned")
            
            # Generate single consolidated XML file
            if all_results:
                consolidated_xml_path = os.path.join(self.output_dir, "consolidated_test_results.xml")
                self.generate_consolidated_xml(all_results, consolidated_xml_path)
                self.show_xml_comparison_summary(all_results, consolidated_xml_path)
                self.update_status_thread("All image comparisons complete!")
            else:
                self.root.after(0, lambda: messagebox.showerror("Comparison Error", 
                                                              "No comparisons could be completed. Please check the folders."))
                self.update_status_thread("Image comparison failed")
                
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Comparison Error", 
                                                          f"An error occurred during image comparison: {str(e)}"))
            self.update_status_thread("Image comparison failed")
        finally:
            self.root.after(0, self.comparison_complete)
    
    def generate_consolidated_xml(self, all_results, output_path):
        """Generate a single consolidated XML file with all test results"""
        try:
            # Calculate overall statistics
            total_images = len(all_results)
            passed_count = sum(1 for result in all_results if result['validation_result'] == 'pass')
            failed_count = total_images - passed_count
            total_sections = sum(result['total_comparisons'] for result in all_results)
            total_failed_sections = sum(len(result['failed_sections']) for result in all_results)
            
            # Generate XML content
            xml_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<consolidated_test_results>
    <summary>
        <total_images>{total_images}</total_images>
        <passed_images>{passed_count}</passed_images>
        <failed_images>{failed_count}</failed_images>
        <total_sections>{total_sections}</total_sections>
        <total_failed_sections>{total_failed_sections}</total_failed_sections>
        <threshold>99.95%</threshold>
    </summary>
    <test_results>
"""
            
            # Add individual test results
            for result in all_results:
                target_name = result['target_name']
                validation_result = result['validation_result']
                total_comparisons = result['total_comparisons']
                failed_sections = result['failed_sections']
                
                xml_content += f"""        <test_result>
            <file_name>{target_name}</file_name>
            <validation_result>{validation_result}</validation_result>
            <total_sections>{total_comparisons}</total_sections>
            <failed_sections>{len(failed_sections)}</failed_sections>
"""
                
                # Add failed section details if any
                if failed_sections:
                    xml_content += "            <failed_section_details>\n"
                    for section in failed_sections:
                        xml_content += f"""                <section>
                    <filename>{section['filename']}</filename>
                    <similarity>{section['similarity']}%</similarity>
                </section>
"""
                    xml_content += "            </failed_section_details>\n"
                
                xml_content += "        </test_result>\n"
            
            xml_content += """    </test_results>
</consolidated_test_results>"""
            
            # Save XML file
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(xml_content)
            
            print(f"\nConsolidated XML result saved to: {output_path}")
            print(f"Total images tested: {total_images}")
            print(f"Passed: {passed_count}, Failed: {failed_count}")
            
        except Exception as e:
            print(f"Error generating consolidated XML: {e}")
            raise e

    def show_xml_comparison_summary(self, all_results, consolidated_xml_path):
        """Show summary of all XML comparison results"""
        try:
            # Create summary message
            summary_message = f"All {len(all_results)} comparisons completed successfully!\n\n"
            
            passed_count = 0
            failed_count = 0
            
            for result in all_results:
                target_name = result['target_name']
                validation_result = result['validation_result']
                total_comparisons = result['total_comparisons']
                failed_sections = result['failed_sections']
                
                summary_message += f"📁 {target_name}:\n"
                summary_message += f"   Total sections: {total_comparisons}\n"
                summary_message += f"   Failed sections: {len(failed_sections)}\n"
                summary_message += f"   Status: {'✅ PASSED' if validation_result == 'pass' else '❌ FAILED'}\n\n"
                
                if validation_result == 'pass':
                    passed_count += 1
                else:
                    failed_count += 1
            
            summary_message += f"Overall Results:\n"
            summary_message += f"✅ Passed: {passed_count}/{len(all_results)}\n"
            summary_message += f"❌ Failed: {failed_count}/{len(all_results)}\n\n"
            summary_message += f"Consolidated XML file: {os.path.basename(consolidated_xml_path)}"
            
            # Show summary dialog
            if failed_count == 0:
                self.root.after(0, lambda: messagebox.showinfo("All Comparisons Passed! ✅", summary_message))
            else:
                # Show detailed results for failed comparisons
                self.root.after(0, lambda: self.show_failed_xml_comparisons(all_results))
                
        except Exception as e:
            print(f"Error creating comparison summary: {e}")
            self.root.after(0, lambda: messagebox.showinfo("Comparison Complete", 
                                                         f"All {len(all_results)} comparisons completed. Check Desktop for consolidated XML file."))
    
    def show_failed_xml_comparisons(self, all_results):
        """Show detailed results for failed XML comparisons"""
        try:
            # Create new window for failed comparisons
            failed_window = tk.Toplevel(self.root)
            failed_window.title("Comparison Results - Failed Images")
            failed_window.geometry("1000x600")
            failed_window.configure(bg='#f0f0f0')
            
            # Make window modal
            failed_window.transient(self.root)
            failed_window.grab_set()
            
            # Title
            title_label = tk.Label(failed_window, text="Comparison Results - Failed Images", 
                                 font=("Arial", 18, "bold"), bg='#f0f0f0', fg='#333')
            title_label.pack(pady=20)
            
            # Create scrollable frame
            canvas = tk.Canvas(failed_window, bg='#f0f0f0')
            scrollbar = tk.Scrollbar(failed_window, orient="vertical", command=canvas.yview)
            scrollable_frame = tk.Frame(canvas, bg='#f0f0f0')
            
            scrollable_frame.bind(
                "<Configure>",
                lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
            )
            
            canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)
            
            canvas.pack(side="left", fill="both", expand=True, padx=20, pady=10)
            scrollbar.pack(side="right", fill="y")
            
            # Show results for each failed target image
            for result in all_results:
                target_name = result['target_name']
                validation_result = result['validation_result']
                failed_sections = result['failed_sections']
                
                if validation_result == 'fail':  # Only show failed comparisons
                    # Create frame for this target image
                    target_frame = tk.LabelFrame(scrollable_frame, text=f"❌ {target_name} - {len(failed_sections)} Failed Sections", 
                                               font=("Arial", 12, "bold"), bg='#f0f0f0')
                    target_frame.pack(fill=tk.X, pady=10)
                    
                    # Show failed sections (limit to first 10 for display)
                    display_sections = failed_sections[:10]
                    for i, section in enumerate(display_sections):
                        section_frame = tk.Frame(target_frame, bg='#f0f0f0')
                        section_frame.pack(fill=tk.X, pady=2, padx=10)
                        
                        section_label = tk.Label(section_frame, 
                                               text=f"  • {section['filename']}: {section['similarity']}% similarity", 
                                               font=("Arial", 10), bg='#f0f0f0', fg='#d32f2f')
                        section_label.pack(anchor=tk.W)
                    
                    if len(failed_sections) > 10:
                        more_label = tk.Label(target_frame, 
                                            text=f"  ... and {len(failed_sections) - 10} more failed sections", 
                                            font=("Arial", 10, "italic"), bg='#f0f0f0', fg='#666')
                        more_label.pack(anchor=tk.W, padx=10)
                    
                    # Show note about consolidated XML
                    xml_label = tk.Label(target_frame, 
                                       text=f"  Details available in consolidated XML file", 
                                       font=("Arial", 9), bg='#f0f0f0', fg='#666')
                    xml_label.pack(anchor=tk.W, padx=10, pady=5)
            
            # Add close button
            close_btn = tk.Button(failed_window, text="Close", command=failed_window.destroy,
                                bg='#2196F3', fg='white', font=("Arial", 12, "bold"),
                                width=10, height=2)
            close_btn.pack(pady=20)
            
        except Exception as e:
            print(f"Error creating failed comparisons window: {e}")
            messagebox.showerror("Error", f"Could not display failed comparisons: {str(e)}")
    
    def start_complete_workflow(self):
        """Start the complete workflow: Background Removal → Splitting → Comparison"""
        # Validate inputs
        target_folder = self.actual_target_folder_path
        golden_path = self.golden_image_path.get()
        
        if not target_folder or not golden_path:
            messagebox.showerror("Error", "Please select both target folder and golden image first.")
            return
        
        if len(self.target_images_list) == 0:
            messagebox.showerror("Error", "No valid images found in target folder")
            return
            
        if not os.path.isdir(target_folder):
            messagebox.showerror("Error", f"Target path is not a valid folder:\n{target_folder}")
            return
            
        if not os.path.isfile(golden_path):
            messagebox.showerror("Error", f"Golden path is not a valid file:\n{golden_path}")
            return
            
        # Check file extensions for golden image
        valid_extensions = ('.jpg', '.jpeg', '.png', '.bmp', '.tiff')
        if not golden_path.lower().endswith(valid_extensions):
            messagebox.showerror("Error", f"Golden file is not a supported image format:\n{golden_path}")
            return
            
        # Disable all buttons and start progress
        self.process_all_btn.configure(state='disabled', text="Processing...")
        self.process_btn.configure(state='disabled')
        self.split_btn.configure(state='disabled')
        self.compare_btn.configure(state='disabled')
        self.workflow_progress.start()
        self.status_label.configure(text="🚀 Starting complete workflow...", fg='#FF9800')
        
        # Run complete workflow in separate thread
        thread = threading.Thread(target=self.process_complete_workflow)
        thread.daemon = True
        thread.start()
        
    def process_complete_workflow(self):
        """Process the complete workflow in background thread"""
        try:
            # Step 1: Background Removal
            self.update_status_thread("Step 1/3: Removing backgrounds...")
            self.process_background_removal()
            
            if not hasattr(self, 'target_no_bg_paths') or not self.target_no_bg_paths or not self.golden_no_bg_path:
                self.root.after(0, lambda: messagebox.showerror("Error", "Background removal failed"))
                return
                
            # Step 2: Image Splitting
            self.update_status_thread("Step 2/3: Splitting images...")
            self.process_image_splitting()
            
            # Step 3: Image Comparison
            self.update_status_thread("Step 3/3: Comparing images...")
            
            # Get golden base name for folder paths
            golden_base = os.path.splitext(os.path.basename(self.golden_image_path.get()))[0]
            golden_sections_folder = os.path.join(self.output_dir, golden_base, f"{golden_base}_no_background_sections")
            
            # Check if golden sections folder exists
            if not os.path.exists(golden_sections_folder):
                self.root.after(0, lambda: messagebox.showerror("Error", "Image splitting failed - golden sections folder not found"))
                return
            
            # Check if all target sections folders exist
            if not hasattr(self, 'target_folders') or not self.target_folders:
                self.root.after(0, lambda: messagebox.showerror("Error", "Image splitting failed - target folders not found"))
                return
                
            # Run comparison
            self.process_image_comparison(golden_sections_folder)
            
            self.update_status_thread("✅ Complete workflow finished successfully!")
            
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Workflow Error", 
                                                          f"An error occurred during the complete workflow: {str(e)}"))
            self.update_status_thread("❌ Complete workflow failed")
        finally:
            self.root.after(0, self.workflow_complete)
    
    def workflow_complete(self):
        """Called when complete workflow is finished"""
        self.workflow_progress.stop()
        self.process_all_btn.configure(state='normal', text="🚀 Process All")
        self.status_label.configure(text="✅ Complete workflow finished!", fg='#4CAF50')
    
    def comparison_complete(self):
        """Called when comparison is complete"""
        self.compare_progress.stop()
        self.compare_btn.configure(state='normal', text="Compare Split Images")
        self.status_label.configure(text="✅ Image comparison complete!", fg='#4CAF50')

def main():
    root = tk.Tk()
    app = SimpleImageInputGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()