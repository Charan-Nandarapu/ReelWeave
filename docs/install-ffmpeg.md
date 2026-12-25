# Install FFmpeg

FFmpeg assembles the narration, visual scenes and subtitles into the final video. It must be installed as a system tool and available on your PATH.

## Windows

1. Open the FFmpeg download page: https://ffmpeg.org/download.html
2. Under Windows, follow a linked Windows build provider. Download a current static build archive.
3. Extract the archive to a permanent folder, for example `C:\\ffmpeg`.
4. Open the extracted folder and locate its `bin` directory (it contains `ffmpeg.exe`).
5. Add that `bin` directory to the Windows **Path** environment variable:
   - Open Start and search for **Edit the system environment variables**.
   - Select **Environment Variables**.
   - Under your user variables, select **Path** and choose **Edit**.
   - Add the full path to the FFmpeg `bin` folder, for example `C:\\ffmpeg\\bin`.
6. Save the dialogs and open a new PowerShell window.
7. Verify:

```powershell
ffmpeg -version
```

## macOS

If Homebrew is installed:

```bash
brew update
brew install ffmpeg
ffmpeg -version
```

Homebrew: https://brew.sh/

## Ubuntu / Debian Linux

```bash
sudo apt update
sudo apt install -y ffmpeg
ffmpeg -version
```

## Verify FFmpeg is discoverable

Run:

```bash
ffmpeg -version
```

The command should print FFmpeg version and build information. If the terminal cannot find the command, check that the FFmpeg `bin` directory is on PATH and reopen the terminal.

ReelWeave's GitHub Actions workflow installs FFmpeg on its hosted Ubuntu runner itself. You still need FFmpeg installed for local rendering.

Official FFmpeg documentation: https://ffmpeg.org/documentation.html
