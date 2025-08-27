# DateDump - Media Organizer

A blazing-fast command-line tool to organize photos and videos from your camera to your NAS (or any destination) by capture date. Perfect for photographers and content creators who need to quickly organize large media collections.

## ✨ Features

- 📸 **Smart Date Detection**: Extracts dates from EXIF metadata for photos, falls back to file modification time
- 🎬 **Video Support**: Handles all major video formats (MP4, MOV, MTS, etc.)
- 📁 **Clean Organization**: Creates `YYYY/YYYY-MM/YYYY-MM-DD/` folder structure automatically
- 🔍 **Duplicate Detection**: Intelligently skips identical files to save space
- 🚀 **Dry Run Mode**: Preview changes before committing
- 📊 **Progress Tracking**: Beautiful progress bars and summary tables
- 🎨 **RAW Support**: Works with RAW formats from all major camera manufacturers

## 🚀 Installation

### Quick Install (Recommended)

Install DateDump globally so you can use it from anywhere:

```bash
# Clone the repository
git clone https://github.com/thomasgt/datedump.git
cd datedump

# Run the install script
./install.sh

# Now you can use datedump from anywhere!
datedump /source/path /destination/path
```

This installs `datedump` as a global command using [uv](https://github.com/astral-sh/uv), which automatically manages the Python environment and dependencies.

### Install uv first (if needed)

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### Alternative: Run without installing

If you prefer not to install globally:

```bash
# Clone and run directly
git clone https://github.com/thomasgt/datedump.git
cd datedump
uv run datedump /source/path /destination/path

# Or use uvx to run from GitHub (once published)
uvx --from git+https://github.com/thomasgt/datedump.git datedump /source /dest
```

## 📖 Usage Examples

### Basic Usage

Organize all media from your camera's SD card:

```bash
datedump /Volumes/CAMERA/DCIM /nas/photos
```

### Dry Run (Preview Mode)

See what would happen without copying any files:

```bash
datedump --dry-run /Volumes/CAMERA/DCIM /nas/photos
```

### Include Duplicates

By default, DateDump skips identical files. To copy duplicates with new names:

```bash
datedump --no-skip-duplicates /source /destination
```

### Output Example

```
Media Organizer
Source: /Volumes/CAMERA/DCIM
Destination: /nas/photos
Found 1,247 media files to process.

Processing media files... ━━━━━━━━━━━━━━━━━━━━━ 100% 1247/1247

┌─────────────────┬──────────────────────────────┬─────────────────┐
│ Source          │ Destination                  │ Status          │
├─────────────────┼──────────────────────────────┼─────────────────┤
│ IMG_0001.jpg    │ 2024/2024-11/2024-11-15/... │ copied          │
│ IMG_0002.RAF    │ 2024/2024-11/2024-11-15/... │ copied          │
│ MOV_0003.mp4    │ 2024/2024-11/2024-11-16/... │ copied          │
│ IMG_0004.jpg    │ 2024/2024-11/2024-11-16/... │ skipped (dup)   │
└─────────────────┴──────────────────────────────┴─────────────────┘

Summary:
  copied: 1,120
  skipped (duplicate): 127
```

## 🛠️ Alternative Installation Methods

### Using pip in a virtual environment

```bash
git clone https://github.com/thomasgt/datedump.git
cd datedump
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -e .
datedump /source/path /destination/path
```

### Direct script execution

```bash
git clone https://github.com/thomasgt/datedump.git
cd datedump
pip install pillow click rich
python datedump.py /source/path /destination/path
```

## 📸 Supported Formats

### Image Formats
- **Standard**: JPG, PNG, GIF, BMP, TIFF, WEBP, HEIC/HEIF
- **RAW Formats by Brand**:
  - Canon: CR2, CR3, CRW
  - Nikon: NEF, NRW
  - Sony: ARW, SRF, SR2
  - Fujifilm: RAF
  - Olympus: ORF
  - Panasonic: RW2
  - Pentax: PEF, PTX
  - Hasselblad: FFF, 3FR
  - Phase One: IIQ
  - Leica: RWL
  - And many more...

### Video Formats
- **Camera**: MP4, MOV, MTS, M2TS, AVCHD
- **Professional**: MXF, ProRes
- **Phone**: MP4, MOV, 3GP
- **Web**: WEBM, FLV
- **Other**: AVI, MKV, WMV, MPG, MPEG

## 🎯 How It Works

1. **Scans** source directory recursively for all media files
2. **Extracts** dates from:
   - EXIF DateTimeOriginal (highest priority)
   - EXIF DateTimeDigitized
   - EXIF DateTime
   - File modification time (fallback)
3. **Organizes** into `YYYY/YYYY-MM/YYYY-MM-DD/` structure
4. **Handles** duplicates intelligently:
   - Compares file size and MD5 hash
   - Skips identical files
   - Renames different files with same name
5. **Preserves** all file metadata during copy

## 🚦 Command Line Options

```
Usage: datedump [OPTIONS] SOURCE DESTINATION

Arguments:
  SOURCE        Source directory containing media files
  DESTINATION   Destination directory for organized files

Options:
  -n, --dry-run         Preview operations without copying files
  --no-skip-duplicates  Don't skip duplicate files
  --help                Show help message and exit
```

## 🔧 Managing Your Installation

Once installed with `./install.sh`, you can:

```bash
# Check installed version
uv tool list

# Upgrade to latest version
cd /path/to/datedump
git pull
uv tool upgrade datedump

# Uninstall
uv tool uninstall datedump
```

## 💡 Tips

- **Performance**: DateDump uses efficient streaming for large files and shows progress bars for long operations
- **Safety**: Always run with `--dry-run` first to preview the organization structure
- **Incremental Backups**: Run periodically - DateDump will only copy new files
- **Mixed Media**: Photos and videos from the same day go into the same date folder
- **NAS Usage**: Works great with network drives - just use the mounted path

## 📋 Requirements

- Python 3.10 or higher
- Works on macOS, Linux, and Windows

## 📄 License

MIT License - feel free to use this tool however you like!

## 🤝 Contributing

Contributions are welcome! Feel free to submit issues or pull requests on [GitHub](https://github.com/thomasgt/datedump).

## 🙏 Acknowledgments

Built with excellent Python libraries:
- [Pillow](https://pillow.readthedocs.io/) for EXIF extraction
- [Click](https://click.palletsprojects.com/) for CLI interface
- [Rich](https://rich.readthedocs.io/) for beautiful terminal output