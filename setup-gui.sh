#!/bin/bash

# AI-Terminal GUI Setup Script
# Makes the GUI AppImage easy to use with desktop integration

set -e

echo "🤖 AI-Terminal GUI Setup"
echo "========================"
echo ""

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Make AppImage executable
echo "🔧 Making AppImage executable..."
chmod +x "$SCRIPT_DIR/AI-Terminal-GUI.AppImage"

# Create desktop shortcut
echo "🖥️  Creating desktop shortcut..."
DESKTOP_DIR="$HOME/Desktop"
cp "$SCRIPT_DIR/AI-Terminal.desktop" "$DESKTOP_DIR/"

# Update desktop file paths (make them absolute)
sed -i "s|Exec=.*|Exec=$SCRIPT_DIR/launch-gui.sh|" "$DESKTOP_DIR/AI-Terminal.desktop"
sed -i "s|Icon=.*|Icon=$SCRIPT_DIR/AppDir/ai-terminal.svg|" "$DESKTOP_DIR/AI-Terminal.desktop"

# Make desktop shortcut executable
chmod +x "$DESKTOP_DIR/AI-Terminal.desktop"

echo ""
echo "✅ Setup complete!"
echo ""
echo "🎯 How to use:"
echo "   • Double-click the 'AI Terminal' icon on your desktop"
echo "   • Or run: ./launch-gui.sh"
echo "   • Or run: ./AI-Terminal-GUI.AppImage"
echo ""
echo "📱 The GUI will open with an easy-to-use interface for AI commands!"
echo ""
echo "🧹 Desktop shortcut created at: $DESKTOP_DIR/AI-Terminal.desktop"