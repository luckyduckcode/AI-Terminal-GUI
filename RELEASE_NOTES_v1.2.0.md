# AI Terminal v1.2.0 Release

## 🚀 Major Enhancements

### RAG System Integration
- **Man Page Indexing**: 70+ Linux commands indexed for accurate AI planning
- **Smart Documentation Retrieval**: Offline knowledge base for enhanced command accuracy
- **New CLI Flag**: `--index-man` for building and updating knowledge base

### Enhanced Context Awareness
- **Shell History Integration**: Last 10 commands included in AI planning
- **Environment Variables**: PATH, HOME, USER, SHELL, LANG context
- **Comprehensive OS Detection**: Better system awareness for command generation

### Advanced Command Processing
- **Automatic Validation**: Command typo correction and safety checks
- **Smart Enhancement**: Colors, error handling, and optimization added automatically
- **Path Safety**: Validation and root operation prevention

### Improved Reliability
- **Retry Logic**: Up to 3 attempts for failed API calls
- **Better Error Handling**: Enhanced user feedback and graceful degradation
- **Context-Aware Safety**: Improved risk assessment and correction

## 📦 Downloads

- **AI-Terminal-GUI-v1.2.0.AppImage** (44.3 MB) - Ready-to-run Linux application
- **AI-Terminal-GUI-v1.2.0.zip** (44.1 MB) - Complete distribution package

## 🛠️ Installation

### AppImage (Recommended)
```bash
chmod +x AI-Terminal-GUI-v1.2.0.AppImage
./AI-Terminal-GUI-v1.2.0.AppImage
```

### From Source
```bash
git clone https://github.com/luckyduckcode/AI-Terminal-GUI.git
cd AI-Terminal-GUI
pip install -e .
ai --help
```

## 🎯 Usage Examples

```bash
# Basic usage
ai "list files in current directory"

# With RAG indexing (first time setup)
ai --index-man "find large files"

# GUI mode
./AI-Terminal-GUI-v1.2.0.AppImage
```

## 🔧 System Requirements

- Linux (x86_64)
- Python 3.8+ (for source installation)
- Ollama with llama3.2:3b model (for AI functionality)

## 📋 Changelog

See [CHANGELOG.md](CHANGELOG.md) for complete release notes.

---

**Full Release Notes**: https://github.com/luckyduckcode/AI-Terminal-GUI/releases/tag/v1.2.0
