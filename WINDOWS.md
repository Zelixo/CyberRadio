# Running Cyber Radio on Windows

This guide explains how to set up Cyber Radio on Windows 10 or 11.

## 1. Install Python
Download and install the latest version of Python from [python.org](https://www.python.org/). Make sure to check **"Add Python to PATH"** during installation.

## 2. Install GTK4 and Libadwaita
The easiest way to get GTK4 on Windows for Python is via MSYS2 or using `gvsbuild`.

### Using MSYS2 (Recommended)
1. Download and install [MSYS2](https://www.msys2.org/).
2. Open the **MSYS2 UCRT64** terminal.
3. Run the following command to install GTK4 and Libadwaita:
   ```bash
   pacman -S mingw-w64-ucrt-x86_64-gtk4 mingw-w64-ucrt-x86_64-libadwaita mingw-w64-ucrt-x86_64-python-gobject
   ```
4. Add `C:\msys64\ucrt64\bin` to your Windows System PATH.

## 3. Install MPV Shared Library
Cyber Radio uses MPV for audio playback.
1. Download the latest **shared library** (not the EXE) from [mpv.io](https://mpv.io/installation/) or [shinchiro's builds](https://mpv.io/installation/). Look for something like `mpv-dev-x86_64-*.7z`.
2. Extract the `mpv-1.dll` from the archive.
3. Place `mpv-1.dll` in the root of the Cyber Radio project folder or in a folder already in your PATH.

## 4. Install FFmpeg and Songrec (Optional)
Required for song identification:
1. **FFmpeg**: Download from [gyan.dev](https://www.gyan.dev/ffmpeg/builds/) and add the `bin` folder to your PATH.
2. **Songrec**: Download the Windows binary from the [Songrec Releases page](https://github.com/marin-m/songrec/releases) and add it to your PATH.

## 5. Setup Cyber Radio
1. Open a Command Prompt or PowerShell in the project directory.
2. Install Python dependencies:
   ```powershell
   pip install -r requirements.txt
   pip install winsdk  # For Windows Media Controls
   ```
3. Run the application:
   ```powershell
   python native_radio.py
   ```

## Troubleshooting
- **DLL Load Failed**: Ensure `mpv-1.dll` and the GTK4 binaries are in your PATH.
- **No Sound**: Ensure your audio device is active and recognized by Windows.
