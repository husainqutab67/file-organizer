# File Management System

A desktop file organizer built with Python and Tkinter. It provides a simple graphical interface for browsing a folder and applying common file-management tasks.

## Features

- Select and browse a folder
- View file names, categories, and sizes
- Search files by name or category
- Organize files into category folders
- Rename files in sequential order
- Convert supported images to PNG
- Detect duplicate files by SHA-256 hash
- Undo the most recent supported operation
- View file and subfolder counts

## Organization Categories

Files are grouped using their file extensions:

| Category | Example extensions |
|---|---|
| Images | `.jpg`, `.jpeg`, `.png`, `.webp`, `.bmp`, `.gif`, `.tiff` |
| Videos | `.mp4`, `.mkv`, `.mov`, `.avi`, `.webm`, `.wmv` |
| Documents | `.pdf`, `.doc`, `.docx`, `.txt`, `.xlsx`, `.ppt`, `.csv` |
| Audio | `.mp3`, `.wav`, `.aac`, `.flac`, `.ogg`, `.m4a` |
| Archives | `.zip`, `.rar`, `.7z`, `.tar`, `.gz` |
| Code | `.py`, `.js`, `.html`, `.css`, `.java`, `.cpp`, `.c`, `.php` |
| Others | Any extension not listed above |

## Requirements

- Windows
- Python 3.9 or newer
- Pillow

Tkinter is normally included with standard Python installations on Windows.

## Installation

Open PowerShell in the project folder and install Pillow:

```powershell
python -m pip install pillow
```

If needed, make sure `python` is available on your system `PATH`.

## Run the Application

```powershell
python .\main.py
```

Select a folder with **Select Folder**, then use the sidebar or header action buttons.

## Actions

### Organize Files

Moves files from the selected folder into category folders such as `Images`, `Documents`, or `Others`. Existing destination filenames receive a numbered suffix.

### Rename Files

Renames files in the selected folder sequentially, starting at `0`, while preserving their file extensions.

### Convert Images

Converts supported image files to PNG. Original files are moved to `.fm_recovery` so they can be restored with Undo.

### Find Duplicates

Recursively scans the selected folder and reports files with identical SHA-256 hashes. The `.fm_recovery` folder is excluded.

### Undo

Reverses the latest operation that has not already been undone. Operation history is stored in `data\history.json`.

## Project Structure

```text
FileManagementSystem/
|-- main.py                  # Tkinter interface and application actions
|-- app/
|   `-- __init__.py
|-- core/
|   |-- file_operations.py   # Categories, hashing, movement, PNG conversion
|   `-- undo_manager.py      # Operation history and undo handling
|-- data/
|   `-- history.json         # Recorded operations
`-- README.md
```

## Notes

- File actions modify the selected folder immediately after confirmation.
- Review the selected folder carefully before organizing or renaming files.
- Undo depends on the original or recovery path remaining available and the destination not being changed externally.
