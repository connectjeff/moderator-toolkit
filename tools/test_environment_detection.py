#!/usr/bin/env python3
"""Test environment detection and subprocess fallback for Moderator Toolkit."""

import sys
from pathlib import Path

# Add tools to path for import
tools_path = Path(__file__).parent
sys.path.insert(0, str(tools_path))

def test_environment_detection():
    """Test that we can detect the current Python environment."""
    print("=" * 60)
    print("Testing Environment Detection")
    print("=" * 60)

    try:
        from tools.pyodide_workaround import is_pyodide, get_environment_info

        print(f"is_pyodide(): {is_pyodide()}")
        env_info = get_environment_info()
        print(f"Environment info:")
        for key, value in env_info.items():
            print(f"  {key}: {value}")
    except ImportError:
        print("pyodide_workaround not available")

    print()

def test_subprocess_availability():
    """Test subprocess availability in current environment."""
    print("=" * 60)
    print("Testing Subprocess Availability")
    print("=" * 60)

    try:
        import subprocess
        result = subprocess.run(['echo', 'hello'], capture_output=True, text=True)
        print(f"✓ subprocess works (native Python)")
        print(f"  Output: {result.stdout.strip()}")
    except Exception as e:
        print(f"✗ subprocess not available: {e}")

    # Test in Pyodide specifically
    try:
        from tools.pyodide_workaround import run_shell_command, is_pyodide

        if is_pyodide():
            print("  In Pyodide environment, subprocess is NOT available")
            print("  Attempting to call run_shell_command()...")
            try:
                result = run_shell_command(['echo', 'test'])
                print(f"  Unexpected success: {result}")
            except EnvironmentError as e:
                print(f"  Expected error received:")
                print(f"    {str(e)[:200]}...")
        else:
            result = run_shell_command(['echo', 'hello from subprocess'])
            print(f"  ✓ run_shell_command works: {result.stdout.strip()}")
    except ImportError:
        print("  pyodide_workaround not available for testing")

    print()

def test_import_tool():
    """Test the import_tool function."""
    print("=" * 60)
    print("Testing Import Tool Function")
    print("=" * 60)

    try:
        from tools.pyodide_workaround import import_tool, is_pyodide

        if is_pyodide():
            print("  In Pyodide environment, import_tool should raise EnvironmentError")
            try:
                tool = import_tool(__file__)
                print(f"  Unexpected success: imported {tool}")
            except EnvironmentError as e:
                print(f"  Expected error received (import_tool blocked in Pyodide)")
        else:
            # Test importing this file as a module
            tool = import_tool(__file__)
            print(f"  ✓ import_tool works: imported {tool.__name__}")
    except ImportError:
        print("  pyodide_workaround not available for testing")

    print()

def test_ocr_detection():
    """Test OCR environment detection."""
    print("=" * 60)
    print("Testing OCR Environment Detection")
    print("=" * 60)

    try:
        from tools.pyodide_workaround import is_pyodide, run_tesseract_ocr

        if is_pyodide():
            print("  In Pyodide environment, OCR via Tesseract is NOT available")
            print("  Attempting run_tesseract_ocr()...")
            try:
                # Create a dummy PIL image
                from PIL import Image
                img = Image.new('RGB', (100, 100), color='white')
                result = run_tesseract_ocr(img)
                print(f"  Unexpected success: {result}")
            except EnvironmentError as e:
                error_msg = str(e)
                if "Pyodide" in error_msg or "Tesseract" in error_msg:
                    print(f"  Expected error received (OCR blocked in Pyodide)")
                    # Print first 200 chars of helpful message
                    print(f"    {error_msg[:200]}...")
                else:
                    print(f"  Unexpected error: {e}")
        else:
            print("  In native Python environment, OCR is available")
            print("  (Would need tesseract executable installed to test fully)")
    except ImportError:
        print("  pyodide_workaround not available for testing")

    print()

def main():
    """Run all tests."""
    test_environment_detection()
    test_subprocess_availability()
    test_import_tool()
    test_ocr_detection()

    print("=" * 60)
    print("Environment Test Complete")
    print("=" * 60)

    if 'emscripten' in sys.platform:
        print("\nDetected Pyodide environment.")
        print("Note: Subprocess and some Python operations are limited.")
        print("Use shell_command tool through agent framework when needed.")
    else:
        print("\nDetected native Python environment.")
        print("Subprocess operations should work normally.")

if __name__ == "__main__":
    main()
