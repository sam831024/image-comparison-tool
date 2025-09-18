import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk
import os
import threading
from main_function import remove_background

class BackgroundRemovalGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Image Processing Tool - Step 2")
        self.root.geometry("1000x700")
        self.root.configure(bg='#f0f0f0')
        
        # Variables to store file paths
        self.target_image_path = tk.StringVar()
        self.golden_image_path = tk.StringVar()
        self.output_dir = os.path.expanduser("~/Desktop")  # Fixed to desktop
        
        # Variables to store processed image paths
        self.target_no_bg_path = None
        self.golden_no_bg_path = None
        
        self.setup_ui()
        
    def setup_ui(self):
        # Main title
        title_label = tk.Label(self.root, text="Image Processing Tool", 
                              font=("Arial", 24, "bold"), bg='#f0f0f0')
        title_label.pack(pady=15)
        
        # Subtitle
        subtitle_label = tk.Label(self.root, text="Step 2: Background Removal", 
                                 font=("Arial", 14), bg='#f0f0f0', fg='#666666')
        subtitle_label.pack(pady=5)
        
        # Create main frame
        main_frame = tk.Frame(self.root, bg='#f0f0f0')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=15)
        
        # Input section
        self.create_input_section(main_frame)
        
        # Processing section
        self.create_processing_section(main_frame)
        
        # Preview section
        self.create_preview_section(main_frame)
        
        # Status section
        self.create_status_section(main_frame)
        
    def create_input_section(self, parent):
        # Input frame
        input_frame = tk.LabelFrame(parent, text="Image Selection", 
                                   font=("Arial", 14, "bold"), bg='#f0f0f0')
        input_frame.pack(fill=tk.X, pady=15)
        
        # Target image input
        target_frame = tk.Frame(input_frame, bg='#f0f0f0')
        target_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(target_frame, text="Target Image:", 
                font=("Arial", 12, "bold"), bg='#f0f0f0').pack(anchor=tk.W)
        
        target_input_frame = tk.Frame(target_frame, bg='#f0f0f0')
        target_input_frame.pack(fill=tk.X, pady=5)
        
        self.target_entry = tk.Entry(target_input_frame, textvariable=self.target_image_path, 
                                   width=50, font=("Arial", 10), state='readonly')
        self.target_entry.pack(side=tk.LEFT, padx=(0, 10))
        
        self.target_browse_btn = tk.Button(target_input_frame, text="Browse", 
                                          command=self.browse_target_image,
                                          bg='#4CAF50', fg='white', font=("Arial", 10, "bold"),
                                          width=10, height=1)
        self.target_browse_btn.pack(side=tk.LEFT)
        
        # Golden image input
        golden_frame = tk.Frame(input_frame, bg='#f0f0f0')
        golden_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(golden_frame, text="Golden Image:", 
                font=("Arial", 12, "bold"), bg='#f0f0f0').pack(anchor=tk.W)
        
        golden_input_frame = tk.Frame(golden_frame, bg='#f0f0f0')
        golden_input_frame.pack(fill=tk.X, pady=5)
        
        self.golden_entry = tk.Entry(golden_input_frame, textvariable=self.golden_image_path, 
                                   width=50, font=("Arial", 10), state='readonly')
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
        
    def browse_target_image(self):
        """Browse for target image"""
        filename = filedialog.askopenfilename(
            title="Select Target Image",
            filetypes=[
                ("Image files", "*.jpg *.jpeg *.png *.bmp *.tiff"),
                ("JPEG files", "*.jpg *.jpeg"),
                ("PNG files", "*.png"),
                ("All files", "*.*")
            ]
        )
        if filename:
            self.target_image_path.set(filename)
            self.load_image_preview(filename, self.target_original_label, "target")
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
            self.golden_image_path.set(filename)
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
            
            # Update entry field to show filename
            filename = os.path.basename(image_path)
            if image_type == "target":
                self.target_entry.configure(state='normal')
                self.target_entry.delete(0, tk.END)
                self.target_entry.insert(0, filename)
                self.target_entry.configure(state='readonly')
            else:
                self.golden_entry.configure(state='normal')
                self.golden_entry.delete(0, tk.END)
                self.golden_entry.insert(0, filename)
                self.golden_entry.configure(state='readonly')
                
        except Exception as e:
            messagebox.showerror("Error", f"Could not load image preview: {str(e)}")
            
    def update_status(self):
        """Update status based on selected images"""
        target_selected = bool(self.target_image_path.get())
        golden_selected = bool(self.golden_image_path.get())
        
        if target_selected and golden_selected:
            self.status_label.configure(text="✅ Both images selected - Ready to remove backgrounds!", 
                                      fg='#4CAF50')
            self.process_btn.configure(state='normal')
        elif target_selected:
            self.status_label.configure(text="⚠️ Target image selected - Please select golden image", 
                                      fg='#FF9800')
            self.process_btn.configure(state='disabled')
        elif golden_selected:
            self.status_label.configure(text="⚠️ Golden image selected - Please select target image", 
                                      fg='#FF9800')
            self.process_btn.configure(state='disabled')
        else:
            self.status_label.configure(text="Ready - Please select both images", 
                                      fg='#666666')
            self.process_btn.configure(state='disabled')
            
    def start_background_removal(self):
        """Start background removal process"""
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
        self.status_label.configure(text="Processing images...", fg='#FF9800')
        
        # Run processing in separate thread
        thread = threading.Thread(target=self.process_background_removal)
        thread.daemon = True
        thread.start()
        
    def process_background_removal(self):
        """Process background removal in background thread"""
        try:
            # Get base names for output files
            target_base = os.path.splitext(os.path.basename(self.target_image_path.get()))[0]
            golden_base = os.path.splitext(os.path.basename(self.golden_image_path.get()))[0]
            
            # Step 1: Remove background from target image
            self.update_status("Removing background from target image...")
            self.target_no_bg_path = os.path.join(self.output_dir, f"{target_base}_no_background.png")
            remove_background(self.target_image_path.get(), self.target_no_bg_path)
            
            # Update target processed preview
            self.root.after(0, lambda: self.load_image_preview(self.target_no_bg_path, 
                                                             self.target_processed_label, "processed"))
            
            # Step 2: Remove background from golden image
            self.update_status("Removing background from golden image...")
            self.golden_no_bg_path = os.path.join(self.output_dir, f"{golden_base}_no_background.png")
            remove_background(self.golden_image_path.get(), self.golden_no_bg_path)
            
            # Update golden processed preview
            self.root.after(0, lambda: self.load_image_preview(self.golden_no_bg_path, 
                                                             self.golden_processed_label, "processed"))
            
            # Step 3: Complete
            self.update_status("Background removal complete!")
            self.root.after(0, lambda: messagebox.showinfo("Success", 
                                                         "Background removal completed successfully!\n\n" +
                                                         f"Target image saved to: {self.target_no_bg_path}\n" +
                                                         f"Golden image saved to: {self.golden_no_bg_path}"))
            
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Processing Error", 
                                                          f"An error occurred during background removal: {str(e)}"))
            self.update_status("Background removal failed")
        finally:
            self.root.after(0, self.processing_complete)
            
    def update_status(self, message):
        """Update status label from worker thread"""
        self.root.after(0, lambda: self.status_label.configure(text=message, fg='#FF9800'))
        
    def processing_complete(self):
        """Called when processing is complete"""
        self.progress.stop()
        self.process_btn.configure(state='normal', text="Remove Backgrounds")
        self.status_label.configure(text="✅ Background removal complete!", fg='#4CAF50')

def main():
    root = tk.Tk()
    app = BackgroundRemovalGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()