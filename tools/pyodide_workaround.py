"""
Cross-environment shell and subprocess utilities for moderator-toolkit.

This module provides compatibility wrappers that work in both:
- Pyodide (browser-based Python compiled with Emscripten)
- Native Python environments

## Environment Detection

Pyodide is detected via `sys.platform == 'emscripten'`.
In Pyodide, subprocess operations are NOT available due to browser security restrictions.

## Usage Examples

### Basic Shell Commands
```python
from tools.pyodide_workaround import run_shell_command, is_pyodide

if not is_pyodide():
    result = run_shell_command(['echo', 'hello'])
else:
    # Use shell_command tool through agent framework instead
    print("Use shell_command in Pyodide environment")
```

### Import Tools Instead of Subprocess
```python
from tools.pyodide_workaround import run_python_script

# Instead of: subprocess.run([sys.executable, script_path, *args])
run_python_script('tools/build_plugin.py', '--arg1', 'value1')
```

### OCR with Environment-Aware Fallback
```python
from tools.pyodide_workaround import run_tesseract_ocr, tesseract_ocr_pil
from PIL import Image

image = Image.open('example.jpg')
text = run_tesseract_ocr(image, lang='eng', psm=6)
```

## Error Handling in Pyodide

When subprocess operations are needed in Pyodide:
1. Use the agent's `shell_command` tool for external commands
2. Use direct Python imports instead of subprocess
3. For OCR, use PIL-based solutions or native Python environment
4. Always check `is_pyodide()` before critical operations
"""

import sys
import os
from pathlib import Path


def is_pyodide():
    """Detect if running in Pyodide environment.

    Returns:
        bool: True if running in Pyodide, False otherwise
    """
    return 'emscripten' in sys.platform


def get_environment_info():
    """Get information about the current Python environment.

    Returns:
        dict: Environment details including platform, subprocess capability, etc.
    """
    return {
        "platform": sys.platform,
        "is_pyodide": is_pyodide(),
        "python_version": sys.version,
        "subprocess_available": not is_pyodide(),
        "working_directory": str(Path.cwd()),
    }


def run_shell_command(command, workdir=None, capture_output=True):
    """
    Cross-environment shell command execution.

    Args:
        command: List of command arguments, or string for shell=True
        workdir: Working directory for the command (ignored in Pyodide)
        capture_output: Whether to capture stdout/stderr

    Returns:
        CompletedProcess-like object with:
            - stdout: captured output (or None if capture_output=False)
            - stderr: captured error output
            - returncode: process exit code

    Raises:
        EnvironmentError: If subprocess is not available in Pyodide
        FileNotFoundError: If command executable not found (native only)
    """
    if is_pyodide():
        raise EnvironmentError(
            "subprocess not available in Pyodide environment.\n"
            "\n"
            "To fix this, you have three options:\n"
            "1. Run this script in a native Python environment\n"
            "2. Use the shell_command tool through the agent framework\n"
            "3. Replace subprocess calls with native Python alternatives\n"
            "\n"
            f"Environment details: {get_environment_info()}"
        )

    # Native Python - use subprocess normally
    import subprocess

    try:
        result = subprocess.run(
            command,
            capture_output=capture_output,
            text=True,
            cwd=workdir,
            check=False
        )
        return result
    except FileNotFoundError as e:
        raise FileNotFoundError(f"Command not found: {command[0]}") from e


def import_tool(script_path, module_name=None):
    """
    Import a Python tool module for direct function calls.

    This replaces subprocess patterns like:
        subprocess.run([sys.executable, str(launcher), *args])

    With direct function calls:
        tool = import_tool(launcher)
        tool.main(*args)

    Args:
        script_path: Path to the Python script
        module_name: Optional name for the module (defaults to script filename)

    Returns:
        module: The imported module object

    Raises:
        EnvironmentError: If running in Pyodide
        ImportError: If module cannot be imported
    """
    if is_pyodide():
        raise EnvironmentError(
            "Cannot import Python modules in Pyodide.\n"
            "\n"
            "To fix this, run in native Python environment:\n"
            f"  python -c \"import sys; exec(open('{script_path}').read())\"\n"
            "\n"
            f"Or replace subprocess calls with direct function imports.\n"
            f"Environment details: {get_environment_info()}"
        )

    # Native Python - import module directly
    import importlib.util

    if module_name is None:
        script_path_obj = Path(script_path)
        module_name = script_path_obj.stem

    spec = importlib.util.spec_from_file_location(module_name, script_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load module from {script_path}")

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def call_tool_function(script_path, function_name, *args, **kwargs):
    """
    Call a specific function from a Python tool script.

    Args:
        script_path: Path to the Python script
        function_name: Name of the function to call
        *args: Positional arguments for the function
        **kwargs: Keyword arguments for the function

    Returns:
        Result of the function call

    Raises:
        EnvironmentError: If running in Pyodide
        AttributeError: If function not found
    """
    module = import_tool(script_path)

    if not hasattr(module, function_name):
        raise AttributeError(f"Module {module.__name__} has no attribute '{function_name}'")

    func = getattr(module, function_name)
    return func(*args, **kwargs)


def get_file_content(path):
    """
    Read file content (works in both Pyodide and native Python).

    This replaces os/pathlib patterns that may fail in Pyodide.

    Args:
        path: Path to file

    Returns:
        str: File contents
    """
    # pathlib works in Pyodide for files within accessible paths
    try:
        return Path(path).read_text()
    except (OSError, UnicodeDecodeError) as e:
        raise IOError(f"Cannot read file {path}: {e}")


def write_file_content(path, content, mode='w'):
    """
    Write file content (works in both Pyodide and native Python).

    Args:
        path: Path to file
        content: Content to write
        mode: Write mode ('w' for text, 'wb' for binary)
    """
    try:
        with open(path, mode) as f:
            f.write(content)
    except OSError as e:
        raise IOError(f"Cannot write file {path}: {e}")


class SubprocessError(Exception):
    """
    Exception raised when subprocess operations fail due to environment.

    Attributes:
        original_error: The underlying error from subprocess
        message: User-friendly message about the limitation
    """
    def __init__(self, original_error=None, message=None):
        self.original_error = original_error
        if message is None:
            message = (
                "Subprocess operation not supported in this environment.\n"
                "This appears to be a Pyodide (browser-based Python) environment."
            )
        super().__init__(message)
        self.original_error = original_error


# Convenience function for common pattern
def run_python_script(script_path, *args, **kwargs):
    """
    Run a Python script by importing and calling its main function.

    This replaces the pattern:
        subprocess.run([sys.executable, script_path, *args])

    With:
        run_python_script(script_path, *args)

    Args:
        script_path: Path to Python script
        *args: Arguments to pass to main()
        **kwargs: Additional arguments

    Returns:
        Result from main() or None
    """
    # Check for --help or help argument and show usage
    if '--help' in args or '-h' in args:
        print(f"Help for {script_path}:")
        try:
            module = import_tool(script_path)
            if hasattr(module, '__doc__') and module.__doc__:
                print(module.__doc__)
            if hasattr(module, 'main'):
                import argparse
                # Try to get argument parser from main
                try:
                    import inspect
                    sig = inspect.signature(module.main)
                    print(f"Arguments: {sig}")
                except:
                    pass
        except EnvironmentError as e:
            print(str(e))
        return None

    try:
        module = import_tool(script_path)
        if hasattr(module, 'main'):
            return module.main(*args, **kwargs)
        else:
            raise AttributeError(f"Script {script_path} has no main() function")
    except EnvironmentError as e:
        print(str(e))
        raise


# OCR utilities for Pyodide compatibility
def tesseract_ocr_pil(image, lang='eng', psm=6):
    """
    Perform OCR on a PIL Image without subprocess.

    This provides a Pyodide-compatible alternative to:
        subprocess.run(['tesseract', image_path, 'stdout', '--psm', str(psm), '-l', lang, 'tsv'])

    Args:
        image: PIL Image object
        lang: Language code (default: 'eng')
        psm: Page segmentation mode (default: 6)

    Returns:
        str: OCR output in TSV format

    Raises:
        ImportError: If pytesseract not available (Pyodide limitation)
        EnvironmentError: If running in Pyodide without pytesseract
    """
    if is_pyodide():
        # Try to import pytesseract, but it likely won't be available in Pyodide
        try:
            import pytesseract
            # Convert PIL Image to bytes for pytesseract
            import io
            if image.mode != 'RGB':
                image = image.convert('RGB')
            buffer = io.BytesIO()
            image.save(buffer, format='PNG')
            buffer.seek(0)
            # Run OCR with pytesseract
            result = pytesseract.image_to_string(image, lang=lang, config=f'--psm {psm}')
            return result
        except ImportError:
            raise EnvironmentError(
                "OCR requires pytesseract which is not available in Pyodide environment.\n"
                "\n"
                "To fix this, you have two options:\n"
                "1. Run this script in a native Python environment with pytesseract installed:\n"
                "   pip install pytesseract\n"
                "2. Use the shell_command tool through the agent framework to run OCR externally\n"
                "\n"
                f"Environment details: {get_environment_info()}"
            )

    # Native Python with subprocess (original tesseract executable)
    import tempfile
    import subprocess

    # Convert PIL Image to temporary file
    with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp:
        if image.mode != 'RGB':
            image = image.convert('RGB')
        image.save(tmp.name, format='PNG')
        tmp_path = tmp.name

    try:
        result = subprocess.run(
            ['tesseract', tmp_path, 'stdout', '--psm', str(psm), '-l', lang, 'tsv'],
            capture_output=True,
            text=True
        )
        return result.stdout
    finally:
        import os
        os.unlink(tmp_path)


def run_tesseract_ocr(image_path, lang='eng', psm=6):
    """
    Run tesseract OCR with environment-aware fallback.

    This replaces the subprocess pattern:
        result = subprocess.run(['tesseract', image_path, 'stdout', '--psm', str(psm), '-l', lang, 'tsv'])

    With environment-aware version:
        text = run_tesseract_ocr(image_path, lang='eng', psm=6)

    Args:
        image_path: Path to image file or PIL Image object
        lang: Language code (default: 'eng')
        psm: Page segmentation mode (default: 6)

    Returns:
        str: OCR output in TSV format

    Raises:
        EnvironmentError: If running in Pyodide without subprocess support
    """
    if is_pyodide():
        # For Pyodide, try to use PIL-based OCR if possible
        from PIL import Image
        if isinstance(image_path, str) or hasattr(image_path, 'read'):
            # Convert path to PIL Image
            if isinstance(image_path, str):
                image = Image.open(image_path)
            else:
                image = image_path
            return tesseract_ocr_pil(image, lang=lang, psm=psm)
        else:
            raise EnvironmentError(
                "subprocess not available in Pyodide environment.\n"
                "To run OCR on images, use a native Python environment.\n"
                "\n"
                f"Environment details: {get_environment_info()}"
            )

    # Native Python - use subprocess normally
    import subprocess
    result = subprocess.run(
        ['tesseract', str(image_path), 'stdout', '--psm', str(psm), '-l', lang, 'tsv'],
        capture_output=True,
        text=True
    )
    return result.stdout


# Backward compatibility aliases
run_command = run_shell_command
exec_script = import_tool
