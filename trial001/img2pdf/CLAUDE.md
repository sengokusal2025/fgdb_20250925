# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a simple Python utility that converts PNG images in a folder to a single PDF file. The project consists of a single script `modified-img2pdf.py` that uses the PIL/Pillow library for image processing.

## Commands

### Running the Script
```bash
python modified-img2pdf.py [folder_path]
```
- If no folder path is provided, it uses the current directory
- Creates `output.pdf` in the specified folder containing all PNG images

### Dependencies
- Requires Python 3 with Pillow library
- Check if Pillow is installed: `python -m pip list | grep -i pillow`
- Install if needed: `pip install Pillow`

## Code Architecture

The script contains two main functions:
- `convert_images_to_pdf()`: Core conversion logic that processes PNG files and creates PDF
- `main()`: Command-line interface handler

Key behaviors:
- Processes only PNG files (case-insensitive)
- Sorts files alphabetically for consistent ordering
- Converts RGBA images to RGB to ensure PDF compatibility
- Saves all images as a single multi-page PDF with 100 DPI resolution
- Output file is always named `output.pdf` and placed in the source folder