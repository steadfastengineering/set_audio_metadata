# Audio Tag Editor (set_tags.py)

A simple, format-aware CLI tool to set audio metadata for one file or an entire directory. Supports setting artist, album, title, album artist, automatic per-file title/track extraction from filenames, and embedding album artwork.

## Features
- Batch mode (directory) or single-file mode
- Set artist, album, title, and album artist
- Derive per-file title and track number from filenames like: `04 None but my own.mp3`
- Embed album cover images (JPEG/PNG) directly into files
- Dry-run mode to preview changes without writing
- Broad format support using mutagen

Supported formats
- MP3 (.mp3)
- MP4/M4A/AAC/M4B (.m4a, .mp4, .aac, .m4b)
- FLAC (.flac)
- OGG/Vorbis (.ogg, .oga)
- Opus (.opus)
- WAV (.wav, .wave)

## Requirements
- Python 3.8+
- mutagen

Install mutagen:
- System/user install:
  - `python3 -m pip install mutagen`
- Inside a virtual environment:
  - `pip install mutagen`

## Quick install (Unix/macOS)
Use the lightweight shell wrapper and installer provided:
```
# From the project root
chmod +x install.sh bin/set-tags
# Optionally set a custom PREFIX (default is /usr/local)
PREFIX=/usr/local ./install.sh

# Now the command is available on your PATH
set-tags --help
```
The wrapper invokes Python and runs `set_tags.py`. To point the wrapper to a different location of set_tags.py, set the environment variable `SET_TAGS_PY`.

## Usage
Basic syntax:
```
set-tags PATH [--artist NAME] [--album NAME] [--title NAME] [--albumartist NAME] [--auto-from-name] [--cover /path/to/image.jpg|.png] [--dry-run]
```

Where `PATH` is either a single audio file or a directory containing audio files.

### Examples
- Single file: set artist/album/title
```
set-tags "/music/song.mp3" --artist "The Band" --album "The Album" --title "The Song"
```

- Directory: set shared artist/album for all files
```
set-tags "/music/AlbumDir" --artist "The Band" --album "The Album"
```

- Derive title and track from filename (e.g., `04 None but my own.mp3` → title="None but my own", track=4):
```
set-tags "/music/AlbumDir" --auto-from-name
```
If `--title` is also provided, it overrides filename-derived titles.

- Embed album cover image for all files in a directory:
```
set-tags "/music/AlbumDir" --cover "/art/album.jpg"
```

- Combine: set common tags, auto title/track per file, and embed cover:
```
set-tags "/music/AlbumDir" --artist "The Band" --album "The Album" --auto-from-name --cover "/art/cover.png"
```

- Preview (no changes made):
```
set-tags "/music/AlbumDir" --auto-from-name --cover "/art/album.jpg" --dry-run
```

## Filename parsing rules (`--auto-from-name`)
The script extracts a per-file track number and title from common patterns:
- `04 Title.ext`
- `4 - Title.ext`
- `04. Title.ext`
- `04) Title.ext`
- `04_Title.ext`

If no pattern matches, the base filename (without extension) is used as the title and track remains unset.

## Artwork embedding (`--cover`)
- Accepts JPEG (.jpg/.jpeg) or PNG (.png)
- Image bytes are embedded into each file’s tags (not a file path reference)
- Format-specific behavior:
  - MP3: ID3 APIC frame
  - M4A/MP4/AAC: `covr` atom (MP4Cover)
  - FLAC: METADATA_BLOCK_PICTURE
  - OGG/Vorbis and Opus: `metadata_block_picture` (base64 encoded)
  - WAV: ID3 chunk with APIC (widely supported, but not universal)

Note: Embedded artwork increases the size of each audio file by the image size.

## Notes and tips
- The script validates image type (JPEG/PNG) and existence before embedding.
- In directory mode, the image is read once and reused for all files.
- Use `--dry-run` to verify the derived titles/tracks and cover embedding before writing.
- If a file already contains artwork, the script replaces it with the provided cover to avoid duplicates.

## Development
- Run with the system Python:
  - `python3 set_tags.py --help`
- Or via the wrapper after install:
  - `set-tags --help`

## License
MIT (see LICENSE)
