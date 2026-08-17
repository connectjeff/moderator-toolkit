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

The required Python package is `pypdf`. The deep historical extractor can optionally use the Poppler `pdftotext` command when `pypdf` cannot recover usable text. Install Poppler separately and place `pdftotext` on `PATH` if that fallback is wanted; the rest of the toolkit does not require it.

## Verify The Runtime

```sh
python --version
python -c "import pypdf; print(pypdf.__version__)"
python -m compileall -q tools
python -m unittest discover -s tests -v
```

The repository's `Cross-platform Python` GitHub Actions workflow runs these checks on macOS and Windows with Python 3.10 and 3.12.

## Configure Private Natick History Sources

The public meeting pipeline under `data/meetings/` does not require private source configuration. The two historical-research scripts need machine-local, read-only source folders and deliberately do not contain Jeff-specific or macOS-specific paths.

1. Copy `config/natick-history-sources.example.json` to `config/natick-history-sources.local.json`.
2. Replace the sample paths with absolute paths for the current computer. JSON paths on Windows may use forward slashes, such as `C:/Users/name/Google Drive/...`, or escaped backslashes.
3. Keep the local file uncommitted; `config/*.local.json` is gitignored.

Run with the default local config:

```sh
python tools/build_natick_history_research.py
python tools/deep_extract_natick_history.py
```

Or specify a different file on either platform:

```sh
python tools/build_natick_history_research.py --source-config "/absolute/path/to/sources.json"
```

The `MODERATOR_TOOLKIT_NATICK_HISTORY_CONFIG` environment variable can also set the default config path.

## Shell Differences

- Commands in the workflow use `python`, which is consistent after activating the virtual environment.
- Quoted paths work in both shells. Run long commands on one line for maximum portability.
- POSIX examples may use `\` for line continuation. PowerShell uses a backtick instead, so copying the one-line form is safer.
- Generated manifests store repository-relative paths with `/`; Python resolves them correctly on macOS and Windows.

## Build Town Review Artifacts

The report builder reruns the local parser/generator pipeline with the active Python interpreter and creates the standard per-town review layout:

```sh
python tools/build_town_reports.py --town-id natick --town-name Natick
```

Use `--package-only` to rebuild review bundles from existing derived meeting artifacts without rerunning parsers. Use one or more `--meeting "SATM 2026"` arguments to limit the run.
