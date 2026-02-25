#!/usr/bin/env sh
set -euo pipefail

# Simple installer for the set-tags CLI.
# - Installs the Python script to $PREFIX/lib/audio-tag-editor/set_tags.py
# - Generates a wrapper at $PREFIX/bin/set-tags that embeds the absolute path
#   to the installed Python script, so it works immediately without env vars.
# Usage:
#   PREFIX=/usr/local ./install.sh
# Default PREFIX is /usr/local

PREFIX="${PREFIX:-/usr/local}"
BINDIR="$PREFIX/bin"
LIBDIR="$PREFIX/lib/audio-tag-editor"

# Ensure we're in the repo root (script's directory)
SCRIPT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"

# Create target directories
mkdir -p "$BINDIR" "$LIBDIR"

# Copy Python script (readable, non-executable is fine here)
install -m 0644 "$SCRIPT_DIR/set_tags.py" "$LIBDIR/set_tags.py"

# Generate wrapper that embeds absolute path to installed script
WRAPPER="$BINDIR/set-tags"
cat > "$WRAPPER" <<'SH'
#!/usr/bin/env sh
# Auto-generated launcher for set-tags (Audio Tag Editor)
PY=python3
command -v "$PY" >/dev/null 2>&1 || PY=python
SET_TAGS_PY_DEFAULT="__SET_TAGS_PY_ABS__"
: "${SET_TAGS_PY:=$SET_TAGS_PY_DEFAULT}"
exec "$PY" "$SET_TAGS_PY" "$@"
SH

# Inject absolute path to installed Python script into the wrapper
# macOS/BSD sed requires an argument to -i; GNU sed does not.
sed -i '' -e "s|__SET_TAGS_PY_ABS__|$LIBDIR/set_tags.py|g" "$WRAPPER" 2>/dev/null || \
  sed -i -e "s|__SET_TAGS_PY_ABS__|$LIBDIR/set_tags.py|g" "$WRAPPER"

chmod 0755 "$WRAPPER"

echo "Installed:"
echo "  Script: $LIBDIR/set_tags.py"
echo "  CLI:    $WRAPPER"
echo "Run: set-tags --help"
