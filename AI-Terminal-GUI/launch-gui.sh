#!/bin/bash

# AI-Terminal GUI Launcher
# Makes it super easy to run the GUI AppImage

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APPIMAGE="$SCRIPT_DIR/AI-Terminal-GUI.AppImage"

if [ ! -f "$APPIMAGE" ]; then
    echo "❌ AI-Terminal-GUI.AppImage not found in $SCRIPT_DIR"
    echo "Please make sure the AppImage is in the same directory as this script."
    exit 1
fi

if [ ! -x "$APPIMAGE" ]; then
    echo "🔧 Making AppImage executable..."
    chmod +x "$APPIMAGE"
fi

echo "🚀 Launching AI-Terminal GUI..."
exec "$APPIMAGE" "$@"