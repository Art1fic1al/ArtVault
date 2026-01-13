#ArtVault v1

ArtVault is a small Python command-line tool to scan and organize image folders.

It was created to help sort a large personal archive of digital art and to practice
basic Python concepts such as file handling, data aggregation, and reporting.


# What it does:
- Recursively scans a folder for supported image files
- Extracts metadata (resolution, orientation, file extension)
- Classifies images by simple color temperature (warm / cool / neutral / unknown)
- Prints a summary to the terminal
- Writes a JSON report (report.json)
- Copies images into categorized folders


#Requirements:
- Python 3.10 or newer
- Pillow library


#Setup (Windows / PowerShell):
1. Open PowerShell in the project folder
2. (Optional) Create and activate a virtual environment
3. Install dependencies:
   pip install pillow


#Usage:

Run summary and JSON report:

	py main.py "C:\Path\To\Your\Images"

Run summary and create sorted copies:

	py main.py "C:\Path\To\Your\Images" --sort


#Outputs:
- Terminal summary
- report.json in the project folder
- sorted\ folder (only if --sort is used)


#Supported image formats:
png, jpg, jpeg, webp, gif, bmp, tiff


#Notes:
- Very large or corrupted images may be skipped and listed in warnings
- This project was built iteratively with tooling assistance and refined through debugging