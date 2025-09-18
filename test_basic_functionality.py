#!/usr/bin/env python3
"""
Basic functionality tests for Image Comparison Tool

This script contains basic tests to verify the core functionality
of the Image Comparison Tool.
"""

import os
import sys
import tempfile
import numpy as np
import cv2
from PIL import Image

# Add the current directory to the path so we can import our module
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from simple_image_input_gui import (
    calculate_hamming_distance,
    remove_background,
    split_image_by_pixels
)

def test_hamming_distance_calculation():
    """Test Hamming distance calculation with known values"""
    print("Testing Hamming distance calculation...")
    
    # Create two identical white images
    img1 = np.ones((100, 100, 3), dtype=np.uint8) * 255
    img2 = np.ones((100, 100, 3), dtype=np.uint8) * 255
    
    hamming_dist, similarity = calculate_hamming_distance(img1, img2)
    
    assert hamming_dist == 0, f"Expected Hamming distance 0, got {hamming_dist}"
    assert similarity == 100.0, f"Expected similarity 100.0%, got {similarity}%"
    print("✓ Identical images: Hamming distance = 0, Similarity = 100%")
    
    # Create two completely different images (white vs black)
    img1 = np.ones((100, 100, 3), dtype=np.uint8) * 255
    img2 = np.zeros((100, 100, 3), dtype=np.uint8)
    
    hamming_dist, similarity = calculate_hamming_distance(img1, img2)
    
    assert hamming_dist > 0, f"Expected Hamming distance > 0, got {hamming_dist}"
    assert similarity < 100.0, f"Expected similarity < 100%, got {similarity}%"
    print(f"✓ Different images: Hamming distance = {hamming_dist}, Similarity = {similarity:.2f}%")

def test_background_removal():
    """Test background removal functionality"""
    print("Testing background removal...")
    
    # Create a test image with a simple shape
    img = np.ones((200, 200, 3), dtype=np.uint8) * 255  # White background
    cv2.circle(img, (100, 100), 50, (0, 0, 0), -1)  # Black circle
    
    # Save test image
    with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp_file:
        cv2.imwrite(tmp_file.name, img)
        input_path = tmp_file.name
    
    # Create output path
    with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp_file:
        output_path = tmp_file.name
    
    try:
        # Test background removal
        remove_background(input_path, output_path)
        
        # Check if output file was created
        assert os.path.exists(output_path), "Background removal output file was not created"
        
        # Load and verify the output
        output_img = cv2.imread(output_path)
        assert output_img is not None, "Could not load background removal output"
        
        print("✓ Background removal completed successfully")
        
    finally:
        # Clean up temporary files
        if os.path.exists(input_path):
            os.unlink(input_path)
        if os.path.exists(output_path):
            os.unlink(output_path)

def test_image_splitting():
    """Test image splitting functionality"""
    print("Testing image splitting...")
    
    # Create a test image
    img = np.ones((100, 100, 3), dtype=np.uint8) * 128  # Gray image
    
    # Save test image
    with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp_file:
        cv2.imwrite(tmp_file.name, img)
        input_path = tmp_file.name
    
    try:
        # Test image splitting
        split_count = split_image_by_pixels(input_path, input_path)
        
        # Check if sections folder was created
        sections_folder = input_path.replace('.png', '_sections')
        assert os.path.exists(sections_folder), "Sections folder was not created"
        
        # Check if sections were created
        section_files = [f for f in os.listdir(sections_folder) if f.endswith('.png')]
        assert len(section_files) > 0, "No section files were created"
        assert len(section_files) == split_count, f"Expected {split_count} sections, found {len(section_files)}"
        
        print(f"✓ Image splitting completed: {split_count} sections created")
        
    finally:
        # Clean up temporary files
        if os.path.exists(input_path):
            os.unlink(input_path)
        if os.path.exists(input_path.replace('.png', '_sections')):
            import shutil
            shutil.rmtree(input_path.replace('.png', '_sections'))

def test_file_operations():
    """Test basic file operations and paths"""
    print("Testing file operations...")
    
    # Test path handling
    test_path = "/path/to/test/image.png"
    base_name = os.path.splitext(os.path.basename(test_path))[0]
    assert base_name == "image", f"Expected 'image', got '{base_name}'"
    
    # Test directory creation
    with tempfile.TemporaryDirectory() as temp_dir:
        test_dir = os.path.join(temp_dir, "test_subdir")
        os.makedirs(test_dir, exist_ok=True)
        assert os.path.exists(test_dir), "Directory was not created"
        print("✓ File operations working correctly")

def run_all_tests():
    """Run all tests"""
    print("Running Image Comparison Tool Tests")
    print("=" * 50)
    
    try:
        test_hamming_distance_calculation()
        test_background_removal()
        test_image_splitting()
        test_file_operations()
        
        print("\n" + "=" * 50)
        print("✅ ALL TESTS PASSED!")
        print("The Image Comparison Tool is working correctly.")
        
    except Exception as e:
        print(f"\n❌ TEST FAILED: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
