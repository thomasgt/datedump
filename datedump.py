#!/usr/bin/env python3
"""
Media organizer that copies photos and videos from source to destination,
organizing them by date based on EXIF metadata or file modification time.
"""

import os
import shutil
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Tuple
import hashlib

import click
from PIL import Image
from PIL.ExifTags import TAGS
from rich.console import Console
from rich.table import Table
from rich.progress import track

console = Console()


def get_media_extensions() -> List[str]:
    """Return list of supported image and video file extensions."""
    return [
        # Standard image formats
        '.jpg', '.jpeg', '.png', '.gif', '.bmp',
        '.tiff', '.tif', '.webp', '.heic', '.heif',
        # RAW formats by manufacturer
        '.raw', '.dng',  # Generic/Adobe
        '.cr2', '.cr3', '.crw',  # Canon
        '.nef', '.nrw',  # Nikon
        '.arw', '.srf', '.sr2',  # Sony
        '.orf',  # Olympus
        '.raf',  # Fujifilm
        '.rw2',  # Panasonic
        '.pef', '.ptx',  # Pentax
        '.srw',  # Samsung
        '.x3f',  # Sigma
        '.erf',  # Epson
        '.fff',  # Hasselblad
        '.3fr',  # Hasselblad
        '.dcr', '.kdc',  # Kodak
        '.mef',  # Mamiya
        '.mos',  # Leaf
        '.rwl',  # Leica
        '.iiq',  # Phase One
        '.gpr',  # GoPro
        # Video formats
        '.mp4', '.mov', '.avi', '.mkv', '.wmv',
        '.flv', '.webm', '.m4v', '.mpg', '.mpeg',
        '.3gp', '.3g2', '.mts', '.m2ts', '.ts',
        '.vob', '.ogv', '.dv', '.asf', '.rm',
        '.rmvb', '.m2v', '.f4v', '.f4p', '.f4a',
        '.f4b', '.mod', '.tod', '.qt', '.mxf',
        '.divx', '.xvid', '.bivx', '.mpv', '.mp2v',
        '.m2p', '.m1v', '.m4p', '.mqv', '.amv',
        # Uppercase versions
        '.JPG', '.JPEG', '.PNG', '.GIF', '.BMP',
        '.TIFF', '.TIF', '.WEBP', '.HEIC', '.HEIF',
        '.RAW', '.DNG',
        '.CR2', '.CR3', '.CRW',
        '.NEF', '.NRW',
        '.ARW', '.SRF', '.SR2',
        '.ORF',
        '.RAF',
        '.RW2',
        '.PEF', '.PTX',
        '.SRW',
        '.X3F',
        '.ERF',
        '.FFF',
        '.3FR',
        '.DCR', '.KDC',
        '.MEF',
        '.MOS',
        '.RWL',
        '.IIQ',
        '.GPR',
        # Uppercase video formats
        '.MP4', '.MOV', '.AVI', '.MKV', '.WMV',
        '.FLV', '.WEBM', '.M4V', '.MPG', '.MPEG',
        '.3GP', '.3G2', '.MTS', '.M2TS', '.TS',
        '.VOB', '.OGV', '.DV', '.ASF', '.RM',
        '.RMVB', '.M2V', '.F4V', '.F4P', '.F4A',
        '.F4B', '.MOD', '.TOD', '.QT', '.MXF',
        '.DIVX', '.XVID', '.BIVX', '.MPV', '.MP2V',
        '.M2P', '.M1V', '.M4P', '.MQV', '.AMV'
    ]


def is_media_file(filepath: Path) -> bool:
    """Check if a file is an image or video based on its extension."""
    return filepath.suffix in get_media_extensions()


def get_exif_datetime(media_path: Path) -> Optional[datetime]:
    """Extract capture date from media file EXIF metadata (images only)."""
    try:
        image = Image.open(media_path)
        exifdata = image.getexif()
        
        if not exifdata:
            return None
        
        # Priority order for date fields
        date_fields = [
            36867,  # DateTimeOriginal
            36868,  # DateTimeDigitized
            306,    # DateTime
        ]
        
        for field in date_fields:
            if field in exifdata:
                date_str = exifdata[field]
                try:
                    # EXIF datetime format: "YYYY:MM:DD HH:MM:SS"
                    return datetime.strptime(date_str, "%Y:%m:%d %H:%M:%S")
                except ValueError:
                    continue
        
        return None
    except Exception:
        return None


def get_file_datetime(filepath: Path) -> datetime:
    """Get datetime from EXIF or fall back to file modification time."""
    exif_date = get_exif_datetime(filepath)
    if exif_date:
        return exif_date
    
    # Fall back to file modification time
    return datetime.fromtimestamp(filepath.stat().st_mtime)


def get_destination_path(source_file: Path, dest_root: Path, date: datetime) -> Path:
    """Generate destination path based on date."""
    year = date.strftime("%Y")
    year_month = date.strftime("%Y-%m")
    year_month_day = date.strftime("%Y-%m-%d")
    
    dest_dir = dest_root / year / year_month / year_month_day
    dest_file = dest_dir / source_file.name
    
    return dest_file


def get_unique_filename(filepath: Path) -> Path:
    """Generate a unique filename if file already exists."""
    if not filepath.exists():
        return filepath
    
    base = filepath.stem
    extension = filepath.suffix
    parent = filepath.parent
    counter = 1
    
    while True:
        new_path = parent / f"{base}_{counter}{extension}"
        if not new_path.exists():
            return new_path
        counter += 1


def file_hash(filepath: Path, chunk_size: int = 8192) -> str:
    """Calculate MD5 hash of a file."""
    hash_md5 = hashlib.md5()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(chunk_size), b""):
            hash_md5.update(chunk)
    return hash_md5.hexdigest()


def files_are_identical(file1: Path, file2: Path) -> bool:
    """Check if two files are identical based on size and hash."""
    if file1.stat().st_size != file2.stat().st_size:
        return False
    return file_hash(file1) == file_hash(file2)


def find_all_media(source_dir: Path) -> List[Path]:
    """Recursively find all media files (images and videos) in source directory."""
    media = []
    for root, _, files in os.walk(source_dir):
        for file in files:
            filepath = Path(root) / file
            if is_media_file(filepath):
                media.append(filepath)
    return sorted(media)


def organize_media(
    source_dir: Path,
    dest_dir: Path,
    dry_run: bool = False,
    skip_duplicates: bool = True
) -> List[Tuple[Path, Path, str]]:
    """
    Organize media files from source to destination by date.
    Returns list of (source, destination, status) tuples.
    """
    results = []
    media_files = find_all_media(source_dir)
    
    if not media_files:
        console.print("[yellow]No media files found in source directory.[/yellow]")
        return results
    
    console.print(f"Found [cyan]{len(media_files)}[/cyan] media files to process.")
    
    for media_path in track(media_files, description="Processing media files..."):
        try:
            date = get_file_datetime(media_path)
            dest_path = get_destination_path(media_path, dest_dir, date)
            
            # Check for existing file
            if dest_path.exists():
                if skip_duplicates and files_are_identical(media_path, dest_path):
                    results.append((media_path, dest_path, "skipped (duplicate)"))
                    continue
                else:
                    dest_path = get_unique_filename(dest_path)
                    status = "copied (renamed)"
            else:
                status = "copied"
            
            if not dry_run:
                dest_path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(media_path, dest_path)
                
            results.append((media_path, dest_path, status))
            
        except Exception as e:
            results.append((media_path, None, f"error: {str(e)}"))
    
    return results


def display_results(results: List[Tuple[Path, Path, str]], dry_run: bool = False):
    """Display operation results in a formatted table."""
    table = Table(title="Media Organization Results" + (" (DRY RUN)" if dry_run else ""))
    table.add_column("Source", style="cyan", no_wrap=False)
    table.add_column("Destination", style="green", no_wrap=False)
    table.add_column("Status", style="yellow")
    
    # Group by status for summary
    status_counts = {}
    
    for source, dest, status in results:
        source_str = str(source.name)
        dest_str = str(dest.relative_to(dest.parent.parent.parent.parent) if dest else "N/A")
        
        status_counts[status] = status_counts.get(status, 0) + 1
        
        # Add color coding based on status
        if "error" in status:
            status_style = "[red]" + status + "[/red]"
        elif "skipped" in status:
            status_style = "[yellow]" + status + "[/yellow]"
        else:
            status_style = "[green]" + status + "[/green]"
        
        table.add_row(source_str, dest_str, status_style)
    
    console.print(table)
    
    # Print summary
    console.print("\n[bold]Summary:[/bold]")
    for status, count in status_counts.items():
        console.print(f"  {status}: {count}")


@click.command()
@click.argument('source', type=click.Path(exists=True, file_okay=False, path_type=Path))
@click.argument('destination', type=click.Path(path_type=Path))
@click.option('--dry-run', '-n', is_flag=True, help='Preview operations without copying files')
@click.option('--no-skip-duplicates', is_flag=True, help='Don\'t skip duplicate files')
def main(source: Path, destination: Path, dry_run: bool, no_skip_duplicates: bool):
    """
    Copy photos and videos from SOURCE to DESTINATION, organizing by date.
    
    Files are organized into YYYY/YYYY-MM/YYYY-MM-DD/ folders based on
    EXIF metadata (for photos) or file modification date.
    """
    console.print(f"[bold]Media Organizer[/bold]")
    console.print(f"Source: [cyan]{source}[/cyan]")
    console.print(f"Destination: [green]{destination}[/green]")
    
    if dry_run:
        console.print("[yellow]DRY RUN MODE - No files will be copied[/yellow]\n")
    else:
        console.print()
    
    results = organize_media(
        source,
        destination,
        dry_run=dry_run,
        skip_duplicates=not no_skip_duplicates
    )
    
    if results:
        display_results(results, dry_run=dry_run)
    
    if dry_run and results:
        console.print("\n[yellow]This was a dry run. Use without --dry-run to copy files.[/yellow]")


if __name__ == "__main__":
    main()