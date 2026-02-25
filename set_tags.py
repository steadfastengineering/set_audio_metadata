#!/usr/bin/env python3
"""
Set album/artist (and optionally title) metadata for audio files.

Two modes:
  1. Directory mode: updates ALL audio files in a folder (same album/artist)
  2. Single file mode: updates one specific file (can also set title)

Supported formats: MP3, M4A/AAC, FLAC, OGG, OPUS, WMA, WAV
Requires: mutagen
"""

import argparse
import sys
from pathlib import Path
from typing import Optional, Tuple
import base64

try:
    from mutagen.easyid3 import EasyID3
    from mutagen.mp4 import MP4
    from mutagen.flac import FLAC
    from mutagen.oggopus import OggOpus
    from mutagen.oggvorbis import OggVorbis
    from mutagen.wave import WAVE
except ImportError:
    print("Error: This script requires the 'mutagen' library.", file=sys.stderr)
    print("Install it with: pip install mutagen", file=sys.stderr)
    sys.exit(1)


def set_metadata(
    file_path: Path,
    artist: Optional[str] = None,
    album: Optional[str] = None,
    title: Optional[str] = None,
    albumartist: Optional[str] = None,
    track: Optional[int] = None,
    cover_data: Optional[bytes] = None,
    cover_mime: Optional[str] = None,
) -> bool:
    """Update metadata tags for a single audio file."""
    if not file_path.is_file():
        print(f"  Not a file: {file_path}")
        return False

    suffix = file_path.suffix.lower()

    try:
        if suffix == ".mp3":
            audio = EasyID3(file_path) if file_path.stat().st_size > 0 else EasyID3()

            if artist is not None:
                audio["artist"] = artist
            if album is not None:
                audio["album"] = album
            if title is not None:
                audio["title"] = title
            if albumartist is not None:
                audio["albumartist"] = albumartist
            if track is not None:
                # EasyID3 expects strings; "tracknumber" can be like '4' or '4/10'
                audio["tracknumber"] = str(track)

            audio.save(file_path)

            # Embed cover art using ID3 APIC frame
            if cover_data is not None and cover_mime is not None:
                from mutagen.id3 import ID3, APIC, error
                try:
                    id3 = ID3(file_path)
                except error:
                    id3 = ID3()
                    id3.save(file_path)
                    id3 = ID3(file_path)
                # Remove existing APICs to avoid duplicates
                for k in list(id3.keys()):
                    if k.startswith("APIC"):
                        del id3[k]
                id3.add(
                    APIC(
                        encoding=3,  # UTF-8
                        mime=cover_mime,
                        type=3,      # Cover (front)
                        desc="Cover",
                        data=cover_data,
                    )
                )
                id3.save(file_path)

        elif suffix in [".m4a", ".mp4", ".aac", ".m4b"]:
            audio = MP4(file_path)

            if artist is not None:
                audio["©ART"] = artist  # Artist
            if album is not None:
                audio["©alb"] = album  # Album
            if title is not None:
                audio["©nam"] = title  # Title
            if albumartist is not None:
                audio["aART"] = albumartist  # Album Artist
            if track is not None:
                # MP4 uses 'trkn' as a list of tuples: [(track, total)]
                audio["trkn"] = [(int(track), 0)]
            if cover_data is not None and cover_mime is not None:
                from mutagen.mp4 import MP4Cover
                imageformat = MP4Cover.FORMAT_PNG if cover_mime == "image/png" else MP4Cover.FORMAT_JPEG
                audio["covr"] = [MP4Cover(cover_data, imageformat=imageformat)]

            audio.save(file_path)

        elif suffix == ".flac":
            audio = FLAC(file_path)
            if artist is not None:
                audio["artist"] = artist
            if album is not None:
                audio["album"] = album
            if title is not None:
                audio["title"] = title
            if albumartist is not None:
                audio["albumartist"] = albumartist
            if track is not None:
                audio["tracknumber"] = str(track)
            if cover_data is not None and cover_mime is not None:
                from mutagen.flac import Picture
                # clear existing pictures
                audio.clear_pictures()
                pic = Picture()
                pic.type = 3  # front cover
                pic.mime = cover_mime
                pic.desc = "Cover"
                pic.data = cover_data
                audio.add_picture(pic)
            audio.save()

        elif suffix in [".ogg", ".oga"]:
            try:
                audio = OggOpus(file_path)
            except:
                audio = OggVorbis(file_path)
            if artist is not None:
                audio["artist"] = artist
            if album is not None:
                audio["album"] = album
            if title is not None:
                audio["title"] = title
            if albumartist is not None:
                audio["albumartist"] = albumartist
            if track is not None:
                audio["tracknumber"] = str(track)
            if cover_data is not None and cover_mime is not None:
                from mutagen.flac import Picture
                pic = Picture()
                pic.type = 3
                pic.mime = cover_mime
                pic.desc = "Cover"
                pic.data = cover_data
                encoded = base64.b64encode(pic.write()).decode("ascii")
                audio["metadata_block_picture"] = [encoded]
            audio.save()

        elif suffix == ".opus":
            audio = OggOpus(file_path)
            if artist is not None:
                audio["artist"] = artist
            if album is not None:
                audio["album"] = album
            if title is not None:
                audio["title"] = title
            if albumartist is not None:
                audio["albumartist"] = albumartist
            if track is not None:
                audio["tracknumber"] = str(track)
            if cover_data is not None and cover_mime is not None:
                from mutagen.flac import Picture
                pic = Picture()
                pic.type = 3
                pic.mime = cover_mime
                pic.desc = "Cover"
                pic.data = cover_data
                encoded = base64.b64encode(pic.write()).decode("ascii")
                audio["metadata_block_picture"] = [encoded]
            audio.save()

        elif suffix in [".wav", ".wave"]:
            audio = WAVE(file_path)
            if not audio.tags:
                audio.add_tags()
            tags = audio.tags

            if artist is not None:
                tags["TPE1"] = artist  # Artist
            if album is not None:
                tags["TALB"] = album  # Album
            if title is not None:
                tags["TIT2"] = title  # Title
            if albumartist is not None:
                tags["TPE2"] = albumartist  # Albumartist
            if track is not None:
                tags["TRCK"] = str(track)

            audio.save()

            # Add cover art via ID3 chunk in WAV (if players support it)
            if cover_data is not None and cover_mime is not None:
                from mutagen.id3 import ID3, APIC, error
                try:
                    id3 = ID3(file_path)
                except error:
                    id3 = ID3()
                    id3.save(file_path)
                    id3 = ID3(file_path)
                for k in list(id3.keys()):
                    if k.startswith("APIC"):
                        del id3[k]
                id3.add(
                    APIC(encoding=3, mime=cover_mime, type=3, desc="Cover", data=cover_data)
                )
                id3.save(file_path)

        else:
            print(f"  Skipping unsupported format: {file_path.name}")
            return False

        print(f"  Updated: {file_path.name}")
        return True

    except Exception as e:
        print(f"  Error processing {file_path.name}: {e}")
        return False


def parse_from_filename(name: str) -> Tuple[Optional[int], Optional[str]]:
    """Extract track number and title from names like '04 None but my own.mp3'.
    Handles patterns:
      - '04 Title.ext'
      - '4 - Title.ext'
      - '04. Title.ext'
      - '04) Title.ext'
      - Optional leading/trailing spaces
    Returns (track, title). If no match, returns (None, base_name_without_ext).
    """
    base = name
    # strip extension if present
    if "." in base:
        base = base.rsplit(".", 1)[0]

    s = base.strip()

    import re

    patterns = [
        r"^(?P<num>\d{1,3})\s*[\-_.)]\s*(?P<title>.+)$",  # 01 - Title, 01. Title, 01) Title, 01_Title
        r"^(?P<num>\d{1,3})\s+(?P<title>.+)$",              # 01 Title
        r"^\#?(?P<num>\d{1,3})\s*:?\s*(?P<title>.+)$",    # 01: Title, #01 Title
    ]

    for pat in patterns:
        m = re.match(pat, s)
        if m:
            num = int(m.group("num"))
            title = m.group("title").strip()
            # Normalize title whitespace and capitalization around dashes/underscores
            title = re.sub(r"[_]+", " ", title).strip()
            return num, title

    # If nothing matched, try to clean common prefixes
    return None, s


def main():
    parser = argparse.ArgumentParser(
        description="Update audio file metadata (album/artist/title)."
    )
    parser.add_argument(
        "path", type=str, help="Directory (batch mode) OR single audio file"
    )
    parser.add_argument("--artist", "-a", help="Artist name")
    parser.add_argument("--album", "-l", help="Album name")
    parser.add_argument(
        "--title",
        "-t",
        help="Song title (track name) — especially useful in single-file mode",
    )
    parser.add_argument(
        "--albumartist", "-A", help="Album artist (e.g. 'Various Artists', band name…)"
    )
    parser.add_argument(
        "--dry-run", action="store_true", help="Show changes without modifying files"
    )
    parser.add_argument(
        "--auto-from-name",
        action="store_true",
        help="Derive per-file title and track from filename like '04 Title.ext' (overridden by explicit --title)",
    )
    parser.add_argument(
        "--cover",
        type=str,
        help="Path to an image (JPEG/PNG) to embed as album art",
    )

    args = parser.parse_args()

    # At least one tag to set is required
    if not any([args.artist, args.album, args.title, args.albumartist, args.cover]) and not args.auto_from_name:
        parser.error(
            "You must provide at least one tag (--artist/--album/--title/--albumartist/--cover), or use --auto-from-name"
        )

    target = Path(args.path).resolve()

    if not target.exists():
        print(f"Error: Path does not exist: {target}", file=sys.stderr)
        sys.exit(1)

    print(f"Target: {target}")
    if args.artist:
        print(f"  Artist       → {args.artist}")
    if args.album:
        print(f"  Album        → {args.album}")
    if args.title:
        print(f"  Title        → {args.title}")
    if args.albumartist:
        print(f"  Albumartist  → {args.albumartist}")
    if args.dry_run:
        print("\nDRY RUN — no files will be changed\n")
    if args.auto_from_name and not args.title:
        print("  Auto title/track will be derived from filenames")
    if args.cover:
        print(f"  Cover        → {args.cover}")

    supported = {
        ".mp3",
        ".m4a",
        ".mp4",
        ".aac",
        ".m4b",
        ".flac",
        ".ogg",
        ".oga",
        ".opus",
        ".wav",
        ".wave",
    }

    updated_count = 0
    processed_count = 0

    # Load cover once (if provided)
    cover_data: Optional[bytes] = None
    cover_mime: Optional[str] = None
    if args.cover:
        img_path = Path(args.cover).expanduser().resolve()
        if not img_path.is_file():
            print(f"Error: Cover image not found: {img_path}", file=sys.stderr)
            sys.exit(1)
        ext = img_path.suffix.lower()
        if ext in [".jpg", ".jpeg"]:
            cover_mime = "image/jpeg"
        elif ext == ".png":
            cover_mime = "image/png"
        else:
            print("Error: Cover image must be JPEG or PNG (got %s)" % ext, file=sys.stderr)
            sys.exit(1)
        cover_data = img_path.read_bytes()

    if target.is_dir():
        # Batch / directory mode
        print("→ Directory mode: processing all supported audio files…\n")
        for file_path in sorted(target.iterdir()):
            if file_path.is_file() and file_path.suffix.lower() in supported:
                processed_count += 1
                # Determine title/track per file if requested and not overridden
                per_title = args.title
                per_track = None
                if args.auto_from_name and not args.title:
                    trk, ttl = parse_from_filename(file_path.name)
                    per_title = ttl
                    per_track = trk
                if args.dry_run:
                    msg = f"  Would update: {file_path.name}"
                    if per_track is not None:
                        msg += f" [track={per_track}]"
                    if per_title is not None:
                        msg += f" [title='{per_title}']"
                    if cover_data is not None:
                        msg += " [embed cover]"
                    print(msg)
                else:
                    success = set_metadata(
                        file_path,
                        artist=args.artist,
                        album=args.album,
                        title=per_title,  # per-file if derived
                        albumartist=args.albumartist,
                        track=per_track,
                        cover_data=cover_data,
                        cover_mime=cover_mime,
                    )
                    if success:
                        updated_count += 1

    elif target.is_file():
        # Single file mode
        print("→ Single file mode\n")
        processed_count = 1
        if target.suffix.lower() not in supported:
            print(f"Unsupported file format: {target.suffix}")
            sys.exit(1)

        if args.dry_run:
            msg = f"  Would update: {target.name}"
            if args.auto_from_name and not args.title:
                trk, ttl = parse_from_filename(target.name)
                if trk is not None:
                    msg += f" [track={trk}]"
                if ttl is not None:
                    msg += f" [title='{ttl}']"
            if cover_data is not None:
                msg += " [embed cover]"
            print(msg)
        else:
            per_title = args.title
            per_track = None
            if args.auto_from_name and not args.title:
                per_track, per_title = parse_from_filename(target.name)
            success = set_metadata(
                target,
                artist=args.artist,
                album=args.album,
                title=per_title,
                albumartist=args.albumartist,
                track=per_track,
                cover_data=cover_data,
                cover_mime=cover_mime,
            )
            if success:
                updated_count = 1

    else:
        print("Error: Path must be a directory or a file.", file=sys.stderr)
        sys.exit(1)

    if args.dry_run:
        print(f"\nWould have processed {processed_count} file(s).")
    else:
        print(
            f"\nProcessed {processed_count} file(s), successfully updated {updated_count}."
        )


if __name__ == "__main__":
    main()
