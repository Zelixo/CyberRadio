# Cat Visualizer Improvement Plan

The goal is to make the "Vector Cat" (Kath) more expressive, interactive, and visually integrated with the music playback.

## Proposed Enhancements

### 1. Enhanced Expressiveness (Animation)
- **Ear Twitching**: Add occasional independent ear twitches during "idle" and "playing" states.
- **Improved Blinking**: Add a "blink" animation that isn't just a state switch but a smooth closure.
- **Tail Dynamics**: Make the tail movement more fluid and less repetitive by layering multiple sine waves.
- **Mood States**:
    - **Happy/Vibing**: When music is playing.
    - **Sleepy**: When paused for a long time.
    - **Surprised**: When a new song starts or on click.

### 2. Interactivity
- **Click to Pet**: Add a click controller to `VectorCat` that triggers a "purr" animation (heart particles + specific body wiggle) and perhaps a toast message "Purr...".
- **Hover Effects**: Subtle head tracking or eye movement following the mouse cursor within the drawing area.

### 3. Music Integration
- **Beat Reactivity**: Link the `head_bob` or `breathe_scale` more tightly to the spectrum data (if available) or at least simulate a more "on-beat" feel using the `tick_count`.
- **Mood Colors**: Subtle shifts in the cat's "glow" or particle colors based on the track metadata (e.g., warmer colors for acoustic, cooler for electronic).

### 4. Visual Refinement
- **Better Particles**: Use different shapes (stars, notes, hearts) and vary their rotation/scaling.
- **Shadow/Depth**: Add a soft drop shadow beneath the cat on the "ledge".
- **Environment**: Add a small window or shelf background detail that pulses slightly with the music.

## Implementation Steps

1.  **Modify `VectorCat` in `src/ui/visuals.py`**:
    - Add `Gtk.GestureClick` for "petting" interaction.
    - Implement `mood` state tracking.
    - Update `draw_cat` to include ear twitching and better tail math.
    - Enhance particle system for more variety.
2.  **Update `MainWindow` in `src/ui/main_window.py`**:
    - Connect music events (song change) to cat "surprise" state.
    - Pass more metadata or "energy" levels to the visualizer if possible.
3.  **CSS Tweaks in `assets/style.css`**:
    - Add animations for any new UI elements around the visualizer.

## Mermaid Workflow

```mermaid
graph TD
    A[Music State Change] --> B{State?}
    B -- Playing --> C[Set State: Playing/Vibing]
    B -- Paused --> D[Set State: Idle/Sleepy]
    
    E[User Interaction] --> F{Action?}
    F -- Click --> G[Trigger 'Pet' Animation]
    F -- Hover --> H[Eyes Follow Cursor]
    
    C --> I[Update Visuals]
    D --> I
    G --> I
    H --> I
    I --> J[Redraw DrawingArea]
```
