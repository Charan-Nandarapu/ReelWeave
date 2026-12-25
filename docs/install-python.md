# Install Python 3.11

ReelWeave is written for Python 3.11. Install Python 3.11 rather than assuming the newest Python release will be compatible with every dependency.

## Windows

1. Open https://www.python.org/downloads/release/python-3119/ (or choose a later Python 3.11 maintenance release from https://www.python.org/downloads/).
2. Download the Windows installer matching your computer (normally 64-bit).
3. Run the installer.
4. On the first screen, select **Add python.exe to PATH**.
5. Select **Install Now** and wait for installation to finish.
6. Open a new PowerShell window and verify:

```powershell
py -3.11 --version
python --version
```

The first command should report Python 3.11.x. If `python` points to a different version, use `py -3.11` for the project commands.

## macOS

1. Download a Python 3.11 macOS installer from https://www.python.org/downloads/.
2. Open the downloaded package and follow the installer.
3. Open a new Terminal window and verify:

```bash
python3.11 --version
```

If the command is unavailable, follow the Python installer instructions and reopen Terminal.

## Ubuntu / Debian Linux

On a supported Ubuntu release, first check whether Python 3.11 is available from the configured package sources:

```bash
sudo apt update
sudo apt install -y python3.11 python3.11-venv python3-pip
python3.11 --version
```

If your Ubuntu release does not provide Python 3.11 in its enabled repositories, use the official Python downloads or a trusted Python version manager rather than replacing the system Python.

## Create ReelWeave's isolated environment

From the cloned ReelWeave directory:

**Linux / macOS**

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

**Windows PowerShell**

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

The `.venv` folder contains this project's Python packages and does not modify your system-wide Python installation.

## Verify

With the virtual environment activated:

```bash
python --version
python -m pip --version
python -m pip check
```

If PowerShell blocks environment activation, use the activation guidance from Microsoft's PowerShell documentation or run the commands from Command Prompt using `.venv\\Scripts\\activate.bat`.

Official Python documentation: https://docs.python.org/3.11/using/index.html
