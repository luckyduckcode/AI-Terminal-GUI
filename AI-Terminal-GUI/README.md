# AI-Terminal

An AI-enhanced Linux terminal with safety guardrails and natural language command interpretation.

## Features

- **Natural Language Commands**: Convert plain English instructions into shell commands
- **Safety Guardrails**: Automatic risk assessment with red/yellow/green classification
- **Sandbox Execution**: Run commands in isolated environments (Podman containers or Bubblewrap)
- **Hardware-Aware Scaling**: Automatically configure based on system capabilities
- **Resource Monitoring**: Real-time tracking of system and AI-Terminal processes
- **Customizable GUI**: User-friendly graphical interface with themes
- **Multiple Operation Modes**: Conservative, hybrid, and experimental modes

## Quick Start - GUI AppImage (Easiest!)

### One-Click Setup
```bash
# Download and run the setup script
wget https://raw.githubusercontent.com/yourusername/ai-terminal/main/setup-gui.sh
chmod +x setup-gui.sh
./setup-gui.sh
```

This creates:
- ✅ Executable GUI AppImage
- ✅ Desktop shortcut (double-click to launch)
- ✅ Easy launcher script

### Manual Setup
```bash
# Download the GUI AppImage
wget https://github.com/yourusername/ai-terminal/releases/download/v1.0.0/AI-Terminal-GUI.AppImage
chmod +x AI-Terminal-GUI.AppImage

# Launch the GUI
./AI-Terminal-GUI.AppImage
```

## Other Installation Methods

### Debian/Ubuntu (.deb package)
```bash
# One-line easy install
curl -fsSL https://raw.githubusercontent.com/yourusername/ai-terminal/main/install.sh | bash
```

### From PyPI
```bash
pip install ai-terminal
```

### From Source
```bash
git clone https://github.com/yourusername/ai-terminal.git
cd ai-terminal
pip install .
```

### From PyPI
```bash
pip install ai-terminal
```

### From Source
```bash
git clone https://github.com/yourusername/ai-terminal.git
cd ai-terminal
pip install .
```

## Usage

### Command Line Interface
```bash
ai "list all files in current directory"
ai "show system information"
ai "create a new directory called test"
```

### Resource Monitor
```bash
ai-monitor
```

### Graphical User Interface
```bash
ai-gui
```

## Requirements

- Python 3.8+
- Podman (for experimental mode)
- Ollama with Llama 3.2 3B model (optional, falls back to basic parsing)

## Safety

AI-Terminal includes comprehensive safety measures:
- Command risk assessment before execution
- Sandboxed execution environments
- User approval for potentially dangerous commands
- Context-aware security rules

## License

MIT License