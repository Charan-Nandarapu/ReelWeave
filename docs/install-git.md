# Install Git

Git is used to download ReelWeave and retrieve updates.

## Windows

1. Open the official Git for Windows download page: https://git-scm.com/download/win
2. Download the installer for your Windows version.
3. Run the installer.
4. The default installer selections are suitable for most users. Keep the option to use Git from the command line enabled.
5. Finish the installation.
6. Open **PowerShell** or **Command Prompt** and verify:

```powershell
git --version
```

A version number confirms that Git is installed.

## macOS

1. Open Terminal.
2. Run:

```bash
git --version
```

3. If macOS offers to install Command Line Developer Tools, accept the prompt and complete installation. Alternatively, use the installer linked from https://git-scm.com/download/mac.
4. Run `git --version` again.

## Ubuntu / Debian Linux

Open Terminal and run:

```bash
sudo apt update
sudo apt install -y git
git --version
```

## Clone ReelWeave

After Git is installed:

```bash
git clone https://github.com/Charan-Nandarapu/ReelWeave.git
cd ReelWeave
```

If you are using a fork, replace the repository URL with your fork's URL.

## Common issue

If the terminal says `git: command not found` or that Git is not recognized, close and reopen the terminal. If it still fails, confirm Git was installed and added to your system PATH.

Official documentation: https://git-scm.com/doc
