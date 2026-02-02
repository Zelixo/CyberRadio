# Windows Porting Plan - Cyber Radio

This plan outlines the steps required to make Cyber Radio compatible with Windows 10/11.

## 1. Environment & Dependencies

### GTK4 and Libadwaita
GTK4 is not as straightforward to install on Windows as it is on Linux. We will recommend users use the MSYS2 or gvsbuild approach.
- **Option A (Recommended for users):** MSYS2 with `mingw-w64-x86_64-gtk4` and `mingw-w64-x86_64-libadwaita`.
- **Option B (Alternative):** Pre-compiled binaries via `gvsbuild`.

### MPV
The `python-mpv` module requires `mpv-1.dll` to be in the system PATH or the application directory.
- Users must download the shared library build of MPV.

### Python Dependencies
We need a `requirements.txt` containing:
- `PyGObject` (requires compilation or MSYS2 packages)
- `python-mpv`
- `yt-dlp`
- `musicbrainzngs`
- `requests` (used in api.py)

## 2. Code Modifications

### IPC (`src/core/ipc.py`)
- **Issue:** Uses `/tmp/cyber_radio.sock`.
- **Fix:** Use `os.path.join(tempfile.gettempdir(), "cyber_radio.sock")` for cross-platform compatibility.

### MPRIS / SMTC
- **Issue:** D-Bus/MPRIS is Linux-only.
- **Fix:** Create a unified MediaControl interface.
    -   `src/core/mpris.py`: Stays for Linux.
    -   `src/core/smtc.py`: New implementation for Windows using `winsdk`.
- **Logic:** `MainWindow` will detect the platform and load the appropriate controller.

### UI (`src/ui/main_window.py`)
- **Issue:** Hardcoded paths like `~/Music/CyberRadio`.
- **Fix:** Use `os.path.expanduser("~/Music/CyberRadio")` which works on both, but ensure it creates the directory correctly.
- **Issue:** Application ID and desktop notifications.
- **Fix:** Ensure `Adw.Application` works as expected for notifications on Windows (might need `Toast` or similar).

### Song Recognition (`src/core/recognition.py`)
- **Issue:** CLI tools `ffmpeg` and `songrec` must be installed and in PATH.
- **Fix:** Update documentation to provide Windows installation links for these.

## 3. Implementation Steps

1.  **Branching**: `git checkout -b windows`.
2.  **IPC Update**: Update `SOCKET_PATH` to be dynamic.
3.  **MPRIS Guarding & SMTC Implementation**:
    -   Modify `src/core/mpris.py` to check `sys.platform`.
    -   Implement `src/core/smtc.py` for Windows.
    -   Update `MainWindow` to instantiate the correct media controller based on `sys.platform`.
4.  **Path Normalization**: Audit all file paths for `/` vs `\` (though Python's `os.path` handles most of this, hardcoded `/tmp` or `~` need care).
5.  **Documentation**: Create `WINDOWS.md` and `requirements.txt`.
6.  **Helper Scripts**: Create `run.bat`.

## 4. Mermaid Workflow

```mermaid
graph TD
    A[Start App] --> B{OS Check}
    B -- Linux --> C[Load MPRIS]
    B -- Windows --> D[Skip MPRIS / Load SMTC]
    C --> E[Init IPC on /tmp]
    D --> F[Init IPC on TEMP]
    E --> G[Load UI]
    F --> G[Load UI]
    G --> H[Ready]
```
