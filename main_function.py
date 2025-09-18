# Import required libraries
import cv2
import numpy as np
from PIL import Image, ImageEnhance
import os
import matplotlib.pyplot as plt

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

# Test code - only runs when script is executed directly, not when imported
if __name__ == "__main__":
    print("main_function.py is being run directly.")
    print("This module contains image processing functions.")
    print("To test the functions, import them in another script.")



import cv2
import numpy as np
from PIL import Image
import matplotlib.pyplot as plt
import os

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

# Test code - only runs when script is executed directly, not when imported
if __name__ == "__main__":
    print("main_function.py is being run directly.")
    print("This module contains image processing functions.")
    print("To test the functions, import them in another script.")


import cv2
import numpy as np
import os
import pandas as pd
from PIL import Image
import matplotlib.pyplot as plt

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

def compare_folders(folder1_path, folder2_path, output_excel_path):
    """
    Compare images from two folders based on same filenames using Hamming distance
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
                'Similarity_Percentage': round(similarity_percentage, 2),
                'Folder1_Path': img1_path,
                'Folder2_Path': img2_path
            }
            results.append(result)
            
            print(f"  Hamming Distance: {hamming_dist}")
            print(f"  Similarity: {similarity_percentage:.2f}%")
            
        except Exception as e:
            print(f"  Error processing {filename}: {str(e)}")
            continue
    
    # Create DataFrame
    df = pd.DataFrame(results)
    
    if len(df) == 0:
        print("No successful comparisons completed")
        return None
    
    # Calculate summary statistics
    summary_stats = {
        'Total_Comparisons': len(df),
        'Average_Hamming_Distance': round(df['Hamming_Distance'].mean(), 2),
        'Average_Similarity_Percentage': round(df['Similarity_Percentage'].mean(), 2),
        'Min_Similarity_Percentage': round(df['Similarity_Percentage'].min(), 2),
        'Max_Similarity_Percentage': round(df['Similarity_Percentage'].max(), 2),
        'Std_Similarity_Percentage': round(df['Similarity_Percentage'].std(), 2)
    }
    
    # Save to Excel with multiple sheets
    with pd.ExcelWriter(output_excel_path, engine='openpyxl') as writer:
        # Main comparison results
        df.to_excel(writer, sheet_name='Comparison_Results', index=False)
        
        # Summary statistics
        summary_df = pd.DataFrame(list(summary_stats.items()), columns=['Metric', 'Value'])
        summary_df.to_excel(writer, sheet_name='Summary_Statistics', index=False)
        
        # High similarity results (>90%)
        high_similarity = df[df['Similarity_Percentage'] > 90].copy()
        if len(high_similarity) > 0:
            high_similarity.to_excel(writer, sheet_name='High_Similarity_90plus', index=False)
        
        # Low similarity results (<50%)
        low_similarity = df[df['Similarity_Percentage'] < 50].copy()
        if len(low_similarity) > 0:
            low_similarity.to_excel(writer, sheet_name='Low_Similarity_50minus', index=False)
    
    print(f"\nComparison completed!")
    print(f"Results saved to: {output_excel_path}")
    print(f"Total comparisons: {len(df)}")
    print(f"Average similarity: {summary_stats['Average_Similarity_Percentage']}%")
    print(f"Similarity range: {summary_stats['Min_Similarity_Percentage']}% - {summary_stats['Max_Similarity_Percentage']}%")
    
    return df, summary_stats

def main():
    """
    Main function to run the image comparison
    """
    # Define folder paths
    folder1_path = "/Users/samhuang/Desktop/1111_sections"
    folder2_path = "/Users/samhuang/Desktop/2222_sections"
    output_excel_path = "/Users/samhuang/Desktop/image_similarity_comparison.xlsx"
    
    print("Image Similarity Comparison using Hamming Distance")
    print("=" * 60)
    print(f"Folder 1: {folder1_path}")
    print(f"Folder 2: {folder2_path}")
    print(f"Output Excel: {output_excel_path}")
    print("=" * 60)
    
    # Run comparison
    results = compare_folders(folder1_path, folder2_path, output_excel_path)
    
    if results is not None:
        df, summary_stats = results
        
        # Display top 10 most similar and least similar
        print("\nTop 10 Most Similar Images:")
        print("-" * 40)
        top_similar = df.nlargest(10, 'Similarity_Percentage')
        for _, row in top_similar.iterrows():
            print(f"{row['Filename']}: {row['Similarity_Percentage']}%")
        
        print("\nTop 10 Least Similar Images:")
        print("-" * 40)
        least_similar = df.nsmallest(10, 'Similarity_Percentage')
        for _, row in least_similar.iterrows():
            print(f"{row['Filename']}: {row['Similarity_Percentage']}%")
    
    else:
        print("Comparison failed. Please check the folder paths and try again.")

# Test code - only runs when script is executed directly, not when imported
if __name__ == "__main__":
    print("main_function.py is being run directly.")
    print("This module contains image processing functions.")
    print("To test the functions, import them in another script.")