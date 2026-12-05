# Cross-Platform Setup

The toolkit supports Python 3.10 or newer on macOS and Windows. Runtime code uses `pathlib`, UTF-8 file access, and the active Python interpreter so meeting paths may contain spaces and either platform's native path separators.

## Install Python And Dependencies

Create a virtual environment from the repository root.

macOS:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Windows PowerShell:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If the Windows Python launcher (`py`) is unavailable, install a current Python 3 release and select the installer option that makes Python available to the current user. After the virtual environment is active, repository commands use `python` on both platforms.

Install the required Python package from `requirements.txt`. See the README for optional private OCR dependencies.

## Verify The Runtime

```sh
python --version
python -c "import pypdf; print(pypdf.__version__)"
python tools/check.py
```

Run the checks locally on your platform.

## Shell Differences

- Commands in the workflow use `python`, which is consistent after activating the virtual environment.
- Quoted paths work in both shells. Run long commands on one line for maximum portability.
- POSIX examples may use `\` for line continuation. PowerShell uses a backtick instead, so copying the one-line form is safer.
- Generated manifests store repository-relative paths with `/`; Python resolves them correctly on macOS and Windows.

## Build Town Review Artifacts

The report builder reruns the local parser/generator pipeline with the active Python interpreter and creates the standard per-town review layout:

```sh
python tools/build_town_reports.py --town-id "YOURTOWNID" --town-name "YOURTOWNNAME"
```

Use `--package-only` to rebuild review bundles from existing derived meeting artifacts. To limit the run, pass one or more `--meeting "MEETINGID"` arguments using the IDs in the manifests.
