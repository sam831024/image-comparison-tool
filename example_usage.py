#!/usr/bin/env python3
"""
Example usage script for Image Comparison Tool

This script demonstrates how to use the Image Comparison Tool programmatically
without the GUI interface.
"""

import os
import sys
from simple_image_input_gui import (
    remove_background,
    split_image_by_pixels,
    compare_folders_for_consolidated_xml,
    generate_consolidated_xml
)

def example_basic_usage():
    """Basic example of using the image comparison functions"""
    
    # Example paths (modify these to your actual paths)
    golden_image_path = "path/to/your/golden_image.png"
    target_folder = "path/to/your/target_images/"
    output_dir = "output/"
    
    print("Image Comparison Tool - Example Usage")
    print("=" * 50)
    
    # Check if paths exist
    if not os.path.exists(golden_image_path):
        print(f"Error: Golden image not found at {golden_image_path}")
        print("Please update the golden_image_path variable with a valid path.")
        return
    
    if not os.path.exists(target_folder):
        print(f"Error: Target folder not found at {target_folder}")
        print("Please update the target_folder variable with a valid path.")
        return
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    
    try:
        # Step 1: Remove background from golden image
        print("Step 1: Removing background from golden image...")
        golden_base = os.path.splitext(os.path.basename(golden_image_path))[0]
        golden_no_bg_path = os.path.join(output_dir, f"{golden_base}_no_background.png")
        remove_background(golden_image_path, golden_no_bg_path)
        print(f"✓ Golden image background removed: {golden_no_bg_path}")
        
        # Step 2: Split golden image
        print("Step 2: Splitting golden image into sections...")
        golden_folder = os.path.join(output_dir, golden_base)
        os.makedirs(golden_folder, exist_ok=True)
        golden_split_path = os.path.join(golden_folder, f"{golden_base}_no_background.png")
        
        # Copy and split
        import shutil
        shutil.copy2(golden_no_bg_path, golden_split_path)
        split_count_golden = split_image_by_pixels(golden_split_path, golden_split_path)
        print(f"✓ Golden image split into {split_count_golden} sections")
        
        # Step 3: Process target images
        print("Step 3: Processing target images...")
        target_images = []
        valid_extensions = ('.jpg', '.jpeg', '.png', '.bmp', '.tiff')
        
        for file in os.listdir(target_folder):
            if file.lower().endswith(valid_extensions):
                target_images.append(os.path.join(target_folder, file))
        
        print(f"Found {len(target_images)} target images")
        
        all_results = []
        golden_sections_folder = os.path.join(golden_folder, f"{golden_base}_no_background_sections")
        
        for i, target_image_path in enumerate(target_images):
            target_base = os.path.splitext(os.path.basename(target_image_path))[0]
            print(f"  Processing {i+1}/{len(target_images)}: {target_base}")
            
            # Remove background
            target_no_bg_path = os.path.join(output_dir, f"{target_base}_no_background.png")
            remove_background(target_image_path, target_no_bg_path)
            
            # Split target image
            target_folder_path = os.path.join(output_dir, target_base)
            os.makedirs(target_folder_path, exist_ok=True)
            target_split_path = os.path.join(target_folder_path, f"{target_base}_no_background.png")
            shutil.copy2(target_no_bg_path, target_split_path)
            split_count_target = split_image_by_pixels(target_split_path, target_split_path)
            
            # Compare with golden image
            target_sections_folder = os.path.join(target_folder_path, f"{target_base}_no_background_sections")
            result = compare_folders_for_consolidated_xml(target_sections_folder, golden_sections_folder)
            
            if result:
                all_results.append({
                    'target_name': target_base,
                    'validation_result': result['validation_result'],
                    'total_comparisons': result['total_comparisons'],
                    'failed_sections': result['failed_sections'],
                    'target_folder': target_sections_folder
                })
                print(f"    ✓ Comparison completed: {result['validation_result'].upper()}")
        
        # Step 4: Generate consolidated XML report
        print("Step 4: Generating consolidated XML report...")
        consolidated_xml_path = os.path.join(output_dir, "consolidated_test_results.xml")
        
        # Create a simple consolidated XML generator
        def generate_simple_consolidated_xml(all_results, output_path):
            total_images = len(all_results)
            passed_count = sum(1 for result in all_results if result['validation_result'] == 'pass')
            failed_count = total_images - passed_count
            
            xml_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<consolidated_test_results>
    <summary>
        <total_images>{total_images}</total_images>
        <passed_images>{passed_count}</passed_images>
        <failed_images>{failed_count}</failed_images>
        <threshold>99.95%</threshold>
    </summary>
    <test_results>
"""
            
            for result in all_results:
                xml_content += f"""        <test_result>
            <file_name>{result['target_name']}</file_name>
            <validation_result>{result['validation_result']}</validation_result>
            <total_sections>{result['total_comparisons']}</total_sections>
            <failed_sections>{len(result['failed_sections'])}</failed_sections>
        </test_result>
"""
            
            xml_content += """    </test_results>
</consolidated_test_results>"""
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(xml_content)
        
        generate_simple_consolidated_xml(all_results, consolidated_xml_path)
        print(f"✓ Consolidated XML report generated: {consolidated_xml_path}")
        
        # Summary
        print("\n" + "=" * 50)
        print("PROCESSING COMPLETE!")
        print(f"Total images processed: {len(all_results)}")
        print(f"Passed: {sum(1 for r in all_results if r['validation_result'] == 'pass')}")
        print(f"Failed: {sum(1 for r in all_results if r['validation_result'] == 'fail')}")
        print(f"Output directory: {output_dir}")
        
    except Exception as e:
        print(f"Error during processing: {str(e)}")
        import traceback
        traceback.print_exc()

def example_gui_usage():
    """Example of launching the GUI application"""
    print("Launching Image Comparison Tool GUI...")
    from simple_image_input_gui import main
    main()

if __name__ == "__main__":
    print("Image Comparison Tool - Example Usage")
    print("Choose an option:")
    print("1. Run basic example (programmatic usage)")
    print("2. Launch GUI application")
    
    choice = input("Enter your choice (1 or 2): ").strip()
    
    if choice == "1":
        example_basic_usage()
    elif choice == "2":
        example_gui_usage()
    else:
        print("Invalid choice. Please run the script again and choose 1 or 2.")
