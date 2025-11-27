#!/bin/bash

# AI-Terminal GUI - Just Run It!
# Double-click this file to launch the GUI

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Make sure AppImage is executable
chmod +x "$DIR/AI-Terminal-GUI.AppImage"

# Launch the GUI
exec "$DIR/AI-Terminal-GUI.AppImage" "$@"