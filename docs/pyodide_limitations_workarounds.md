# Pyodide Limitations and Workarounds

## Overview

The Moderator Toolkit supports two execution environments:

| Environment | Use Case | Capabilities |
|-------------|----------|--------------|
| **Pyodide** (browser) | Documentation, UI, file management | Pure Python, JS interop |
| **Native Python** (terminal) | OCR, report generation | Full system access |

## Limitations in Pyodide

### 1. No Subprocess Support
```python
import subprocess
subprocess.run(['tesseract', 'image.png', 'stdout'])
# ❌ Fails: OSError in Pyodide
```

### 2. No External Binary Execution
Cannot run `tesseract`, `pdftk`, or other external executables.

### 3. Host Filesystem Isolation
Cannot access `/Users/jeffalderson/moderator-toolkit` from Pyodide.

## Available Workarounds

### Option 1: Use pyodide_workaround.py
The toolkit provides a compatibility layer:
```python
from tools.pyodide_workaround import run_shell_command, is_pyodide

if not is_pyodide():
    result = run_shell_command(['tesseract', ...])
else:
    # Use native Python terminal instead
    print("Run this in native Python environment")
```

### Option 2: Native Python Terminal
For scripts requiring external tools, switch to native Python:
```bash
cd /Users/jeffalderson/moderator-toolkit
python tools/ocr_tmt4_images.py --input ~/images/
```

### Option 3: Agent Framework Tools
Use browser-based tools (when available):
- `shell_command` tool for CLI operations
- File management through agent interface

## Migration Guide

### From Pyodide to Native Python

**Pyodide (browser) pattern:**
```python
from tools.pyodide_workaround import run_python_script
run_python_script('tools/ocr_tmt4_images.py', '--input', 'images/')
```

**Native Python terminal:**
```bash
python tools/ocr_tmt4_images.py --input images/
```

## Environment Detection Pattern

```python
import sys
from tools.pyodide_workaround import is_pyodide

if is_pyodide():
    print("Running in Pyodide - subprocess not available")
    # Use browser tools or document requirement to switch
else:
    print("Running in native Python - all features available")
    # Run OCR, subprocess calls, etc.
```

## Recommended Workflow

### Daily Tasks
1. **Document review** → Use Pyodide (browser)
2. **OCR processing** → Switch to native Python terminal
3. **Report generation** → Native Python (requires OCR output)

### Troubleshooting
If you see "subprocess not available in Pyodide" error:

1. Check environment:
```python
import sys
print(sys.platform)  # 'emscripten' = Pyodide
```

2. Switch to native Python:
```bash
python --version  # Should show CPython, not Pyodide
```

3. Install required tools:
```bash
pip install -r requirements.txt
brew install tesseract  # macOS
```

## Summary

| Task | Environment |
|------|-------------|
| Edit documentation | Pyodide (browser) |
| Run OCR workflow | Native Python terminal |
| Build reports | Native Python terminal |
| File management | Pyodide (browser) |

**Key rule**: If it uses `subprocess` or external binaries, use native Python.