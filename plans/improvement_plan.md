# Improvement Plan: Cyber Radio

This plan focuses on refining the existing codebase, improving robustness, and enhancing the UI/UX.

## 1. Structural Improvements & Robustness
- **Better Configuration Management:** 
    - Move `FAVORITES_FILE` logic to a dedicated `ConfigManager` in [`src/config.py`](src/config.py).
    - Ensure strict adherence to XDG Base Directory Specification (`~/.config/CyberRadio`).
- **Enhanced Error Handling:**
    - Wrap API calls in [`src/core/api.py`](src/core/api.py) and [`src/core/metadata.py`](src/core/metadata.py) with more granular error reporting.
    - Implement a connection timeout and retry logic for radio streams.
    - Add a "Connection Failed" visual state in the UI.
- **Dependency Management:**
    - Standardize imports and move the `sys.path` hack in [`native_radio.py`](native_radio.py) to a more standard `PYTHONPATH` approach or relative package imports.

## 2. UI/UX & Responsiveness
- **Adaptive UI:**
    - Use `Adw.Breakpoint` or `Adw.Clamp` in [`src/ui/main_window.py`](src/ui/main_window.py) to ensure the player looks good on mobile-sized windows.
    - Improve sidebar behavior: allow it to collapse automatically on small screens.
- **Improved Visual Feedback:**
    - Add a "Buffering" spinner when starting a station.
    - Better handling of long track names (scrolling text or better truncation).
    - Ensure the "Vector Cat" scales properly with the window size.
- **Thread Safety:**
    - Audit `threading.Thread` usages to ensure all UI updates are strictly wrapped in `GLib.idle_add`.

## 3. Playback & Metadata Stability
- **Azuracast & Generic Metadata Sync:**
    - Unify the metadata update logic. Currently, Azuracast and standard ICY metadata follow different paths.
    - Improve the album art fallback logic when a specific track art isn't found.
- **MPV Reliability:**
    - Better handle MPV termination or crashes.

## 4. Proposed Steps for Next Mode (Code)
1.  **Refactor Config**: Centralize favorites and settings management.
2.  **Robust Metadata**: Unify Azuracast and ICY metadata processing.
3.  **Adaptive Layout**: Implement Adwaita breakpoints for responsiveness.
4.  **Error States**: Add visual feedback for connection issues.

Does this plan look correct to you, or should I adjust the focus?
