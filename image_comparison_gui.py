import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import cv2
import numpy as np
from PIL import Image, ImageTk
import os
import threading
import pandas as pd
from main_function import remove_background, split_image_by_pixels, calculate_hamming_distance, compare_folders

class ImageComparisonGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Image Comparison Tool")
        self.root.geometry("1200x800")
        self.root.configure(bg='#f0f0f0')
        
        # Variables to store file paths
        self.target_image_path = tk.StringVar()
        self.golden_image_path = tk.StringVar()
        self.output_dir = os.path.expanduser("~/Desktop")  # Fixed to desktop
        
        # Variables to store processed image paths
        self.target_no_bg_path = None
        self.golden_no_bg_path = None
        self.target_sections_path = None
        self.golden_sections_path = None
        
        # Results storage
        self.comparison_results = None
        
        self.setup_ui()
        
    def setup_ui(self):
        # Main title
        title_label = tk.Label(self.root, text="Image Comparison Tool", 
                              font=("Arial", 20, "bold"), bg='#f0f0f0')
        title_label.pack(pady=10)
        
        # Create main frame
        main_frame = tk.Frame(self.root, bg='#f0f0f0')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Input section
        self.create_input_section(main_frame)
        
        # Process section
        self.create_process_section(main_frame)
        
        # Results section
        self.create_results_section(main_frame)
        
        # Progress bar
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.pack(fill=tk.X, pady=10)
        
        # Status label
        self.status_label = tk.Label(main_frame, text="Ready", 
                                   font=("Arial", 10), bg='#f0f0f0')
        self.status_label.pack(pady=5)
        
    def create_input_section(self, parent):
        # Input frame
        input_frame = tk.LabelFrame(parent, text="Input Images", 
                                   font=("Arial", 12, "bold"), bg='#f0f0f0')
        input_frame.pack(fill=tk.X, pady=10)
        
        # Target image input
        tk.Label(input_frame, text="Target Image:", 
                font=("Arial", 10), bg='#f0f0f0').grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        tk.Entry(input_frame, textvariable=self.target_image_path, 
                width=50, font=("Arial", 9)).grid(row=0, column=1, padx=5, pady=5)
        tk.Button(input_frame, text="Browse", command=self.browse_target_image,
                 bg='#4CAF50', fg='white', font=("Arial", 9)).grid(row=0, column=2, padx=5, pady=5)
        
        # Golden image input
        tk.Label(input_frame, text="Golden Image:", 
                font=("Arial", 10), bg='#f0f0f0').grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        tk.Entry(input_frame, textvariable=self.golden_image_path, 
                width=50, font=("Arial", 9)).grid(row=1, column=1, padx=5, pady=5)
        tk.Button(input_frame, text="Browse", command=self.browse_golden_image,
                 bg='#4CAF50', fg='white', font=("Arial", 9)).grid(row=1, column=2, padx=5, pady=5)
        
        # Output directory info
        tk.Label(input_frame, text="Output Location:", 
                font=("Arial", 10), bg='#f0f0f0').grid(row=2, column=0, sticky=tk.W, padx=5, pady=5)
        tk.Label(input_frame, text="Desktop (Automatic)", 
                font=("Arial", 9), bg='#f0f0f0', fg='#666666').grid(row=2, column=1, sticky=tk.W, padx=5, pady=5)
        
    def create_process_section(self, parent):
        # Process frame
        process_frame = tk.LabelFrame(parent, text="Processing", 
                                     font=("Arial", 12, "bold"), bg='#f0f0f0')
        process_frame.pack(fill=tk.X, pady=10)
        
        # Process buttons frame
        button_frame = tk.Frame(process_frame, bg='#f0f0f0')
        button_frame.pack(pady=10)
        
        # Process button
        self.process_btn = tk.Button(button_frame, text="Start Processing", 
                                   command=self.start_processing,
                                   bg='#FF9800', fg='white', font=("Arial", 12, "bold"),
                                   height=2)
        self.process_btn.pack(side=tk.LEFT, padx=5)
        
        # Clear output button
        self.clear_btn = tk.Button(button_frame, text="Clear Output Folders", 
                                 command=self.clear_output_folders,
                                 bg='#F44336', fg='white', font=("Arial", 10),
                                 height=2)
        self.clear_btn.pack(side=tk.LEFT, padx=5)
        
        # Preview frame
        preview_frame = tk.Frame(process_frame, bg='#f0f0f0')
        preview_frame.pack(fill=tk.X, pady=10)
        
        # Image previews
        self.create_image_preview(preview_frame, "Target Image", 0, 0)
        self.create_image_preview(preview_frame, "Golden Image", 0, 1)
        self.create_image_preview(preview_frame, "Target (No BG)", 1, 0)
        self.create_image_preview(preview_frame, "Golden (No BG)", 1, 1)
        
    def create_image_preview(self, parent, title, row, col):
        frame = tk.LabelFrame(parent, text=title, font=("Arial", 9), bg='#f0f0f0')
        frame.grid(row=row, column=col, padx=5, pady=5, sticky="nsew")
        
        # Image label
        img_label = tk.Label(frame, text="No image", bg='white', width=20, height=8)
        img_label.pack(padx=5, pady=5)
        
        # Store reference for updating
        setattr(self, f"{title.lower().replace(' ', '_').replace('(', '').replace(')', '')}_label", img_label)
        
    def create_results_section(self, parent):
        # Results frame
        results_frame = tk.LabelFrame(parent, text="Comparison Results", 
                                     font=("Arial", 12, "bold"), bg='#f0f0f0')
        results_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Top 5 results
        tk.Label(results_frame, text="Top 5 Most Similar Images:", 
                font=("Arial", 10, "bold"), bg='#f0f0f0').pack(anchor=tk.W, padx=5, pady=5)
        
        # Results treeview
        columns = ('Rank', 'Filename', 'Similarity %', 'Hamming Distance')
        self.results_tree = ttk.Treeview(results_frame, columns=columns, show='headings', height=6)
        
        for col in columns:
            self.results_tree.heading(col, text=col)
            self.results_tree.column(col, width=150)
        
        # Scrollbar for results
        results_scrollbar = ttk.Scrollbar(results_frame, orient=tk.VERTICAL, command=self.results_tree.yview)
        self.results_tree.configure(yscrollcommand=results_scrollbar.set)
        
        self.results_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        results_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Export button
        export_btn = tk.Button(results_frame, text="Export Results to Excel", 
                              command=self.export_results,
                              bg='#9C27B0', fg='white', font=("Arial", 10))
        export_btn.pack(pady=5)
        
    def browse_target_image(self):
        filename = filedialog.askopenfilename(
            title="Select Target Image",
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp *.tiff")]
        )
        if filename:
            self.target_image_path.set(filename)
            self.load_image_preview(filename, "target_image_label")
            
    def browse_golden_image(self):
        filename = filedialog.askopenfilename(
            title="Select Golden Image",
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp *.tiff")]
        )
        if filename:
            self.golden_image_path.set(filename)
            self.load_image_preview(filename, "golden_image_label")
            
    # Removed browse_output_dir method since output is now fixed to desktop
            
    def load_image_preview(self, image_path, label_name):
        try:
            # Load and resize image for preview
            image = Image.open(image_path)
            image.thumbnail((150, 150), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(image)
            
            # Update the label
            label = getattr(self, label_name)
            label.configure(image=photo, text="")
            label.image = photo  # Keep a reference
            
        except Exception as e:
            messagebox.showerror("Error", f"Could not load image preview: {str(e)}")
            
    def start_processing(self):
        # Validate inputs
        if not self.target_image_path.get() or not self.golden_image_path.get():
            messagebox.showerror("Error", "Please select both target and golden images")
            return
            
        if not os.path.exists(self.target_image_path.get()):
            messagebox.showerror("Error", "Target image file does not exist")
            return
            
        if not os.path.exists(self.golden_image_path.get()):
            messagebox.showerror("Error", "Golden image file does not exist")
            return
            
        # Disable process button and start progress
        self.process_btn.configure(state='disabled', text="Processing...")
        self.progress.start()
        self.status_label.configure(text="Starting processing...")
        
        # Run processing in separate thread
        thread = threading.Thread(target=self.process_images)
        thread.daemon = True
        thread.start()
        
    def process_images(self):
        try:
            # Step 1: Remove background from both images (save to desktop)
            self.update_status("Removing background from target image...")
            target_base = os.path.splitext(os.path.basename(self.target_image_path.get()))[0]
            self.target_no_bg_path = os.path.join(self.output_dir, f"{target_base}_no_background.png")
            remove_background(self.target_image_path.get(), self.target_no_bg_path)
            
            self.update_status("Removing background from golden image...")
            golden_base = os.path.splitext(os.path.basename(self.golden_image_path.get()))[0]
            self.golden_no_bg_path = os.path.join(self.output_dir, f"{golden_base}_no_background.png")
            remove_background(self.golden_image_path.get(), self.golden_no_bg_path)
            
            # Update previews
            self.root.after(0, lambda: self.load_image_preview(self.target_no_bg_path, "target_no_bg_label"))
            self.root.after(0, lambda: self.load_image_preview(self.golden_no_bg_path, "golden_no_bg_label"))
            
            # Step 2: Split images (automatically from desktop output)
            self.update_status("Splitting target image...")
            target_split_path = os.path.join(self.output_dir, f"{target_base}_split.png")
            print(f"About to split target image: {self.target_no_bg_path} -> {target_split_path}")
            
            # Clear existing target sections folder if it exists
            target_sections_path = target_split_path.replace('.png', '_sections')
            if os.path.exists(target_sections_path):
                import shutil
                shutil.rmtree(target_sections_path)
                print(f"Cleared existing target sections folder: {target_sections_path}")
            
            split_image_by_pixels(self.target_no_bg_path, target_split_path)
            self.target_sections_path = target_sections_path
            print(f"Target sections path set to: {self.target_sections_path}")
            
            self.update_status("Splitting golden image...")
            golden_split_path = os.path.join(self.output_dir, f"{golden_base}_split.png")
            print(f"About to split golden image: {self.golden_no_bg_path} -> {golden_split_path}")
            
            # Clear existing golden sections folder if it exists
            golden_sections_path = golden_split_path.replace('.png', '_sections')
            if os.path.exists(golden_sections_path):
                import shutil
                shutil.rmtree(golden_sections_path)
                print(f"Cleared existing golden sections folder: {golden_sections_path}")
            
            split_image_by_pixels(self.golden_no_bg_path, golden_split_path)
            self.golden_sections_path = golden_sections_path
            print(f"Golden sections path set to: {self.golden_sections_path}")
            
            # Small delay to ensure folders are fully created
            import time
            time.sleep(0.5)
            
            # Step 3: Compare images using compare_folders function
            self.update_status("Comparing split images...")
            self.compare_folders_automatically()
            
            # Step 4: Display results
            self.update_status("Processing complete!")
            self.root.after(0, self.display_results)
            
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Processing Error", f"An error occurred: {str(e)}"))
            self.update_status("Processing failed")
        finally:
            self.root.after(0, self.processing_complete)
            
    def compare_folders_automatically(self):
        """Compare the split images using compare_folders function and get top 5 most similar"""
        try:
            # Debug: Print the paths being used
            print(f"Target sections path: {self.target_sections_path}")
            print(f"Golden sections path: {self.golden_sections_path}")
            
            # Check if folders exist
            if not os.path.exists(self.target_sections_path):
                raise Exception(f"Target sections folder does not exist: {self.target_sections_path}")
            if not os.path.exists(self.golden_sections_path):
                raise Exception(f"Golden sections folder does not exist: {self.golden_sections_path}")
            
            # Use the compare_folders function from main_function.py
            output_excel_path = os.path.join(self.output_dir, "image_similarity_comparison.xlsx")
            results = compare_folders(self.target_sections_path, self.golden_sections_path, output_excel_path)
            
            if results is not None:
                df, summary_stats = results
                
                # Convert DataFrame to list of dictionaries and get top 5
                results_list = []
                for _, row in df.iterrows():
                    results_list.append({
                        'filename': row['Filename'],
                        'similarity': row['Similarity_Percentage'],
                        'hamming_distance': row['Hamming_Distance']
                    })
                
                # Sort by similarity (highest first) and get top 5
                results_list.sort(key=lambda x: x['similarity'], reverse=True)
                self.comparison_results = results_list[:5]
                
                print(f"Comparison completed! Found {len(df)} matching images.")
                print(f"Average similarity: {summary_stats['Average_Similarity_Percentage']}%")
            else:
                raise Exception("No results returned from compare_folders function")
            
        except Exception as e:
            raise Exception(f"Error comparing images: {str(e)}")
            
    def display_results(self):
        """Display the top 5 results in the treeview"""
        if not self.comparison_results:
            return
            
        # Clear existing results
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)
            
        # Add new results
        for i, result in enumerate(self.comparison_results, 1):
            self.results_tree.insert('', 'end', values=(
                i,
                result['filename'],
                f"{result['similarity']:.2f}%",
                result['hamming_distance']
            ))
            
    def export_results(self):
        """Export results to Excel"""
        if not self.comparison_results:
            messagebox.showwarning("Warning", "No results to export")
            return
            
        try:
            filename = filedialog.asksaveasfilename(
                title="Save Results",
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx")]
            )
            
            if filename:
                df = pd.DataFrame(self.comparison_results)
                df.to_excel(filename, index=False)
                messagebox.showinfo("Success", f"Results exported to {filename}")
                
        except Exception as e:
            messagebox.showerror("Error", f"Could not export results: {str(e)}")
            
    def update_status(self, message):
        """Update status label from worker thread"""
        self.root.after(0, lambda: self.status_label.configure(text=message))
        
    def clear_output_folders(self):
        """Clear existing output folders to avoid conflicts"""
        try:
            import shutil
            
            # Get potential output folder names (now using desktop directly)
            if self.target_image_path.get() and self.golden_image_path.get():
                target_base = os.path.splitext(os.path.basename(self.target_image_path.get()))[0]
                golden_base = os.path.splitext(os.path.basename(self.golden_image_path.get()))[0]
                
                target_sections = os.path.join(self.output_dir, f"{target_base}_split_sections")
                golden_sections = os.path.join(self.output_dir, f"{golden_base}_split_sections")
                
                folders_to_clear = []
                if os.path.exists(target_sections):
                    folders_to_clear.append(target_sections)
                if os.path.exists(golden_sections):
                    folders_to_clear.append(golden_sections)
                
                if folders_to_clear:
                    result = messagebox.askyesno("Clear Folders", 
                                               f"Clear these desktop output folders?\n" + 
                                               "\n".join(folders_to_clear))
                    if result:
                        for folder in folders_to_clear:
                            shutil.rmtree(folder)
                            print(f"Cleared folder: {folder}")
                        messagebox.showinfo("Success", "Desktop output folders cleared successfully!")
                else:
                    messagebox.showinfo("Info", "No output folders found to clear.")
            else:
                messagebox.showwarning("Warning", "Please select both images first.")
                
        except Exception as e:
            messagebox.showerror("Error", f"Could not clear folders: {str(e)}")
    
    def processing_complete(self):
        """Called when processing is complete"""
        self.progress.stop()
        self.process_btn.configure(state='normal', text="Start Processing")

def main():
    root = tk.Tk()
    app = ImageComparisonGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()