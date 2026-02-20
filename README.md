# ArtVault v1.0

ArtVault is a robust Python CLI utility designed for scanning, analyzing, and organizing large image archives. It automates metadata extraction and categorizes files based on visual properties.

## 🚀 Features
* **Recursive Scanning:** Deep-dives into nested directories to find supported formats.
* **Metadata Aggregation:** Extracts resolution, orientation, and file extensions.
* **Visual Classification:** Categorizes images by color temperature (Warm, Cool, Neutral) using hue-based heuristics.
* **Safe Sorting:** Includes `uniquify_path` logic to prevent accidental overwrites when moving files.
* **Dry-Run Preview:** Includes a preview mode to test logic before committing changes to the filesystem.

## 🛠 Tech Stack
* **Language:** Python 3.10+
* **Libraries:** Pillow (image processing)
* **Standard Libs:** `argparse` (CLI), `json` (Reporting), `pathlib` (Filesystem)

## 📥 Usage
1. **Analysis Only (Safe)**
Generates a terminal summary and a report.json file.
`python main.py "C:\Path\To\Images"`

2. **Dry Run (Simulated Sort)**
Preview results without touching your filesystem.
`python main.py "C:\Path\To\Images" --sort --dry-run`

3. **Full Sort**
Executes the physical organization of files into the /sorted directory.
`python main.py "C:\Path\To\Images" --sort`

## 🔍 Development Notes
* **Error Handling:** Built to isolate per-file failures; corrupted or massive images won't crash the entire scan.
* **Process:** This project was built through an iterative, deconstructive learning process. I utilized AI tooling to architect the initial logic, followed by manual refactoring and debugging to ensure structural integrity.