#!/usr/bin/env python3
"""
Installation script for Image Comparison Tool

This script helps users install the Image Comparison Tool and its dependencies.
"""

import os
import sys
import subprocess
import platform

def check_python_version():
    """Check if Python version is compatible"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 7):
        print("❌ Error: Python 3.7 or higher is required")
        print(f"Current version: {version.major}.{version.minor}.{version.micro}")
        return False
    
    print(f"✅ Python version: {version.major}.{version.minor}.{version.micro}")
    return True

def check_pip():
    """Check if pip is available"""
    try:
        import pip
        print("✅ pip is available")
        return True
    except ImportError:
        print("❌ Error: pip is not available")
        print("Please install pip first: https://pip.pypa.io/en/stable/installation/")
        return False

def install_dependencies():
    """Install required dependencies"""
    print("\nInstalling dependencies...")
    
    requirements_file = "requirements.txt"
    if not os.path.exists(requirements_file):
        print(f"❌ Error: {requirements_file} not found")
        return False
    
    try:
        # Install dependencies
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-r", requirements_file
        ])
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing dependencies: {e}")
        return False

def test_installation():
    """Test if the installation was successful"""
    print("\nTesting installation...")
    
    try:
        # Test importing main modules
        import cv2
        print("✅ OpenCV imported successfully")
        
        import numpy as np
        print("✅ NumPy imported successfully")
        
        from PIL import Image
        print("✅ Pillow imported successfully")
        
        import pandas as pd
        print("✅ Pandas imported successfully")
        
        # Test importing our main module
        from simple_image_input_gui import SimpleImageInputGUI
        print("✅ Image Comparison Tool imported successfully")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False

def create_desktop_shortcut():
    """Create a desktop shortcut (Windows only)"""
    if platform.system() != "Windows":
        return
    
    try:
        import winshell
        from win32com.client import Dispatch
        
        desktop = winshell.desktop()
        path = os.path.join(desktop, "Image Comparison Tool.lnk")
        target = os.path.join(os.getcwd(), "simple_image_input_gui.py")
        wDir = os.getcwd()
        icon = target
        
        shell = Dispatch('WScript.Shell')
        shortcut = shell.CreateShortCut(path)
        shortcut.Targetpath = sys.executable
        shortcut.Arguments = f'"{target}"'
        shortcut.WorkingDirectory = wDir
        shortcut.IconLocation = icon
        shortcut.save()
        
        print("✅ Desktop shortcut created")
        
    except ImportError:
        print("ℹ️  Desktop shortcut creation skipped (winshell not available)")
    except Exception as e:
        print(f"ℹ️  Desktop shortcut creation failed: {e}")

def main():
    """Main installation function"""
    print("Image Comparison Tool - Installation Script")
    print("=" * 50)
    
    # Check prerequisites
    if not check_python_version():
        return False
    
    if not check_pip():
        return False
    
    # Install dependencies
    if not install_dependencies():
        return False
    
    # Test installation
    if not test_installation():
        return False
    
    # Create desktop shortcut (Windows only)
    create_desktop_shortcut()
    
    print("\n" + "=" * 50)
    print("🎉 INSTALLATION COMPLETE!")
    print("\nTo run the Image Comparison Tool:")
    print("  python simple_image_input_gui.py")
    print("\nOr use the desktop shortcut (Windows)")
    print("\nFor help and documentation, see README.md")
    
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        print("\n❌ Installation failed. Please check the errors above.")
        sys.exit(1)
    else:
        print("\n✅ Installation completed successfully!")
        sys.exit(0)
