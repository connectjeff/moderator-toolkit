# Moderator Toolkit Quick Reference

## Environment Information

### Current Session
- **Type**: Pyodide (browser-based Python)
- **Python version**: 3.14.2
- **Subprocess**: ❌ Not available
- **External tools**: ❌ Cannot access

### Native Python Environment (macOS)
- **Install Tesseract**: `brew install tesseract`
- **Python packages**: `pip install -r requirements.txt`
- **Required tools**:
  - tesseract (OCR engine)
  - Pillow (image processing)
  - PyPDF2 (PDF handling)

## Common Tasks

### OCR Workflow
```bash
# Navigate to toolkit
cd /Users/jeffalderson/moderator-toolkit

# Run OCR on images
python tools/ocr_tmt4_images.py --input ~/path/to/images/

# Check output in tmt4/working/tesseract/
```

### Report Generation
```bash
# Build town reports from OCR output
python tools/build_town_reports.py

# Check generated reports in dist/
```

### Environment Detection
```python
import sys
from tools.pyodide_workaround import is_pyodide

if is_pyodide():
    print("⚠️  Switch to native Python terminal for OCR operations")
else:
    print("✅ Ready for full toolkit operations")
```

## File Locations

| Location | Purpose |
|----------|---------|
| `tools/` | Python scripts (use native Python) |
| `docs/` | Documentation (Pyodide-safe) |
| `tmt4/` | OCR working files (auto-generated) |
| `dist/` | Final reports (generated output) |

## Script Reference

### OCR Scripts
| Script | Purpose | Environment |
|--------|---------|-------------|
| `ocr_tmt4_images.py` | Process images with Tesseract | Native Python |
| `extract_archived_pdf_text.py` | Extract text from PDFs | Native Python |

### Report Scripts
| Script | Purpose | Environment |
|--------|---------|-------------|
| `build_town_reports.py` | Generate town meeting reports | Native Python |
| `generate_meeting_reports.py` | Create formatted reports | Native Python |

### Utility Scripts
| Script | Purpose | Environment |
|--------|---------|-------------|
| `pyodide_workaround.py` | Cross-environment utilities | Both |
| `test_environment_detection.py` | Verify environment setup | Both |

## Troubleshooting

### "tesseract not found" Error
```bash
# Verify tesseract installation
which tesseract
tesseract --version

# Install on macOS if missing
brew install tesseract
```

### "subprocess not available" Error
```python
# This means you're in Pyodide
import sys
print(sys.platform)  # Should NOT be 'emscripten'

# Solution: Switch to native Python terminal
```

### "File not found" Error
```bash
# Check working directory
pwd

# Verify file exists
ls -la path/to/file
```

## Quick Commands

### Verify Setup (Native Python)
```bash
cd /Users/jeffalderson/moderator-toolkit

# Check Python version
python --version

# Verify tesseract
which tesseract
tesseract --version

# Check dependencies
pip list | grep -E "(Pillow|pytesseract|PyPDF2)"
```

### Run OCR Workflow
```bash
# 1. Prepare images (place in directory)
ls ~/images/

# 2. Run OCR
python tools/ocr_tmt4_images.py --input ~/images/

# 3. Check OCR output
ls tmt4/working/tesseract/
```

### Build Reports
```bash
# Run report builder (requires OCR output)
python tools/build_town_reports.py

# Check generated reports
ls dist/
```

## Support

### For Issues
1. Check environment: `python --version` (should be CPython, not Pyodide)
2. Verify tesseract: `tesseract --version`
3. Check dependencies: `pip list`

### For Questions
- Documentation: `docs/` folder
- Tool descriptions: Check script docstrings (`python tools/script.py --help`)