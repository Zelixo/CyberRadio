# UI Improvement Plan - Cyber Radio

To address the "jank" and inefficient space usage, the following architectural and stylistic changes are proposed.

## 1. Station Grid Refinement
*   **Issue**: `lbl.set_max_width_chars(8)` and manual newline insertion (`raw_name.replace(" ", "\n")`) are causing text clipping and awkward wrapping.
*   **Fix**: 
    *   Switch to standard `Gtk.Label` wrapping with `set_wrap(True)` and `set_wrap_mode(Pango.WrapMode.WORD_CHAR)`.
    *   Increase card width or switch to a list-based view for smaller sidebars if grid doesn't fit.
    *   Remove `set_max_width_chars(8)` to allow the widget to use available space.
    *   Use `Adw.Clamp` if possible to maintain reasonable widths.

## 2. Fixed Tiling Layout Optimization (Hyprland)
*   **Context**: Since this is the Hyprland version, the window will often be tiled to specific ratios (e.g., 50/50, 70/30).
*   **Fix**:
    *   Ensure the sidebar and player containers use `hexpand(True)` appropriately so they fill tiled splits without leaving empty gutters.
    *   Use a `Gtk.Paned` as the main container instead of a simple `Box` so the user can adjust the split between station list and player even when the window is tiled.
    *   Set `min-children-per-line` dynamically for the `FlowBox` to fill the tiled width.

## 3. Player Info Layout
*   **Issue**: Fixed `max_width_chars(25)` for track labels causes truncation even when space is available.
*   **Fix**: 
    *   Use `set_hexpand(True)` on the label container.
    *   Implement horizontal scrolling (Marquee effect) for long titles using a custom CSS animation or `Adw.Carousel` if applicable (though `Gtk.Label` with ellipsize at end is standard, we can improve the layout around it).
    *   Ensure the Art Picture scales proportionally.

## 4. Visual Cohesion (Style)
*   **Issue**: Transparency and borders feel slightly inconsistent.
*   **Fix**: 
    *   Implement a unified **Glassmorphism** effect using `backdrop-filter: blur()` (if supported by the GTK compositor) or more consistent RGBA values.
    *   Refine the `.station-card` hover states to be more subtle.
    *   Add a subtle glow to the active station card.

## 5. Visualizer (Vector Cat)
*   **Issue**: `set_content_height(120)` might be too restrictive on larger screens.
*   **Fix**: 
    *   Allow the cat to expand vertically if the window grows.
    *   Center it more effectively within the player area.

## 6. Mermaid Layout Diagram

```mermaid
graph TD
    Window[Main Window] --> Toast[Toast Overlay]
    Toast --> MainBox[Main Box: Horizontal]
    
    subgraph Sidebar [Sidebar Panel]
        MainBox --> SB_VBox[Vertical Box]
        SB_VBox --> Search[Search + Add]
        SB_VBox --> Scroll[Scrolled Window]
        Scroll --> Grid[FlowBox: Station Grid]
        SB_VBox --> Nav[Navigation Buttons]
    end
    
    subgraph Player [Player Panel]
        MainBox --> P_VBox[Vertical Box]
        P_VBox --> TopBar[Status + Utility Buttons]
        P_VBox --> Vis[Visualizer: Vector Cat]
        P_VBox --> TrackRow[Art + Track Info]
        P_VBox --> CtrlRow[Volume + Play/Pause + Fav]
    end
    
    style Sidebar fill:#1e1e2e,stroke:#313244
    style Player fill:#181825,stroke:#313244
    style Grid fill:#313244,stroke:#cba6f7
```

## Proposed CSS Adjustments (Snippets)

```css
/* Better Label Handling */
.station-label {
    font-size: 14px; /* More reasonable than 24px for grid items */
    font-weight: 700;
    text-align: center;
    margin-top: 5px;
}

/* Responsive Player Info */
.track-title {
    font-size: 18px;
    /* Remove hard character limits in Python, handle via CSS if needed */
}
```
