#!/bin/bash

# AI-Terminal Easy Installer for Debian/Ubuntu
# This script downloads and installs AI-Terminal from the .deb package

set -e

echo "🤖 AI-Terminal Easy Installer"
echo "=============================="
echo ""

# Check if running on Debian/Ubuntu
if ! command -v apt &> /dev/null; then
    echo "❌ This installer is only for Debian/Ubuntu-based systems."
    echo "   For other systems, please use: pip install ai-terminal"
    exit 1
fi

echo "📦 Installing system dependencies..."
sudo apt update
sudo apt install -y wget python3-requests python3-psutil python3-rich

echo ""
echo "⬇️  Downloading AI-Terminal package..."
wget -O ai-terminal.deb "https://github.com/yourusername/ai-terminal/releases/download/v1.0.0/ai-terminal_1.0.0-1_all.deb"

echo ""
echo "⚙️  Installing AI-Terminal..."
sudo dpkg -i ai-terminal.deb

echo ""
echo "🎉 Installation complete!"
echo ""
echo "📖 Usage:"
echo "   ai \"list files in current directory\""
echo "   ai-monitor    # System resource monitor"
echo "   ai-gui        # Graphical interface (requires: sudo apt install python3-tk)"
echo ""
echo "📚 For more information, see: https://github.com/yourusername/ai-terminal"
echo ""
echo "🧹 Cleaning up..."
rm ai-terminal.deb

echo "✅ Done! Enjoy using AI-Terminal!"