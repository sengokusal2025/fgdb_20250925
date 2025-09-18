#!/usr/bin/env python3
"""
Convert all png images in a folder to a single PDF file.
Usage: python img2pdf.py [folder_path]
"""

import os
import sys
from PIL import Image

def convert_images_to_pdf(folder_path, output_filename='output.pdf'):
    """
    Convert all png images in the specified folder to a single PDF file.
    
    Args:
        folder_path (str): Path to the folder containing png images
        output_filename (str): Name of the output PDF file
    
    Returns:
        str: Path to the created PDF file or error message
    """
    try:
        # Ensure folder path exists
        if not os.path.isdir(folder_path):
            return f"Error: '{folder_path}' is not a valid directory"
        
        # Get all png files in the folder
        png_files = [os.path.join(folder_path, f) for f in os.listdir(folder_path) 
                     if f.lower().endswith(('.png', '.png'))]
        
        if not png_files:
            return f"Error: No png files found in '{folder_path}'"
        
        # Sort files by name to ensure consistent order
        png_files.sort()
        
        # Create full output path
        output_path = os.path.join(folder_path, output_filename)
        
        # Open all images
        images = []
        for png_file in png_files:
            img = Image.open(png_file)
            if img.mode == 'RGBA':
                img = img.convert('RGB')
            images.append(img)
        
        # Save the first image as PDF and append the rest
        if images:
            images[0].save(
                output_path,
                save_all=True,
                append_images=images[1:],
                resolution=100.0
            )
            return f"Successfully created PDF: {output_path}"
        else:
            return "Error: Failed to process images"
            
    except Exception as e:
        return f"Error: {str(e)}"

def main():
    """Main function to handle command line arguments and run the conversion."""
    # Get folder path from command line argument or use default
    if len(sys.argv) > 1:
        folder_path = sys.argv[1]
    else:
        print("Usage: python img2pdf.py [folder_path]")
        print("No folder path provided. Using current directory.")
        folder_path = os.getcwd()
    
    # Convert images to PDF
    result = convert_images_to_pdf(folder_path)
    print(result)

if __name__ == "__main__":
    main()
