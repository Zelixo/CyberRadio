# Cyber Radio Layout Improvement Plan

Currently, the player panel feels a bit vertically stacked with the cat in the middle. I propose moving the cat to be the "Center Stage" of the player, with track info and controls organized more efficiently around it.

## Proposed Changes

### 1. "Center Stage" Visualizer
- Increase the height and importance of the `VectorCat`.
- Make it feel like the cat is sitting on a shelf that spans the width of the player panel.
- Implement the `SpectrumVisualizer` (already in the code but unused) as a "background" glow or desk-lamp style effect behind the cat.

### 2. Integrated Track Info
- Move the track info (Title/Artist) to be either:
    - **Floating above the cat**: Using a clean, minimal typography.
    - **Integrated into the "shelf"**: Placing the album art and text on the left/right of the cat's ledge.

### 3. Streamlined Controls
- Keep the play button centered but perhaps make it part of a "Control Console" that looks like it belongs on the cat's desk.
- Group the secondary actions (Favorite, Record, Sleep) into a more cohesive toolbar.

### 4. Mermaid Wireframe Concept

```mermaid
graph TD
    subgraph PlayerPanel [Right Panel]
        A[Status Bar / Toolbar]
        B[Track Title / Artist - Floating]
        C[Cat Visualizer - Center Stage]
        D[Spectrum Bars - Low Profile]
        E[Volume & Play/Pause Console]
    end
```

## Proposed Implementation Steps

1.  **Refactor `MainWindow` Layout**:
    - Change the vertical box structure to a `Gtk.Overlay` or more complex `Gtk.Grid`.
    - Place the `VectorCat` in the center.
    - Overlay track info labels at the top center.
2.  **Enable Spectrum Visualizer**:
    - Integrate the `SpectrumVisualizer` from `visuals.py` into the main window.
    - Position it behind or below the cat to add more "energy" to the view.
3.  **Update CSS**:
    - Create a more "desk-like" appearance for the cat's ledge.
    - Enhance the "Glassmorphism" for the control console.

Would you like me to move forward with this layout reorganization?
