import math
import random
from gi.repository import Gtk, Gdk

class VectorCat(Gtk.DrawingArea):
    """A High-Fidelity Dynamic Long Cat (Kath Edition)."""
    def __init__(self):
        super().__init__()
        # Allow expanding
        self.set_hexpand(True)
        self.set_content_height(160)
        self.set_draw_func(self.draw_cat)

        self.tick_count = 0
        self.current_state = "idle"
        self.mood = "calm" # calm, happy, excited, sleepy, surprised, purring

        # Animation vars
        self.breathe_scale = 0.0
        self.head_bob = 0.0
        self.tail_sway = 0.0
        self.paw_swing = 0.0
        self.ear_twitch_l = 0.0
        self.ear_twitch_r = 0.0
        self.blink_timer = 0
        self.is_blinking = False
        self.wall_pulse = 0.0
        self.purr_timer = 0
        self.surprise_timer = 0
        
        # Mouse tracking
        self.mouse_x = 0
        self.mouse_y = 0

        # Particles (x, y, age, type)
        self.particles = []

        # Interactivity
        click_gesture = Gtk.GestureClick()
        click_gesture.connect("pressed", self.on_click)
        self.add_controller(click_gesture)

        motion_ctrl = Gtk.EventControllerMotion()
        motion_ctrl.connect("motion", self.on_motion)
        self.add_controller(motion_ctrl)

    def on_click(self, gesture, n_press, x, y):
        self.mood = "purring"
        self.purr_timer = 60 # ~2 seconds at 30fps
        # Spawn burst of hearts
        for _ in range(5):
             self.particles.append([
                x / 3 - 50, # Rough coord mapping back to cat space
                y / 3 - 30,
                0,
                "heart"
            ])

    def on_motion(self, controller, x, y):
        self.mouse_x = x
        self.mouse_y = y

    def update(self, state):
        # Treat paused as idle for animation purposes
        anim_state = "idle" if state == "paused" else state
        self.current_state = state
        self.tick_count += 1

        # Wall pulse animation
        self.wall_pulse = (math.sin(self.tick_count * 0.1) + 1) / 2

        # Particle Logic
        spawn_rate = 0.05
        if self.mood == "purring": spawn_rate = 0.2
        elif anim_state == "playing": spawn_rate = 0.08

        if random.random() < spawn_rate:
            p_type = "heart" if random.random() < 0.7 or self.mood == "purring" else "note"
            if random.random() < 0.1: p_type = "star"
            # Spawn near head
            self.particles.append([
                random.uniform(-20, 20), # x offset
                random.uniform(-10, 0),  # y offset
                0,                       # age
                p_type
            ])

        # Update particles
        alive_particles = []
        for p in self.particles:
            p[1] -= 0.6 # Float up
            p[0] += math.sin(p[2] * 0.1) * 0.2 # Sway
            p[2] += 1   # Age
            if p[2] < 100: # Max age
                alive_particles.append(p)
        self.particles = alive_particles

        # Timers
        if self.purr_timer > 0:
            self.purr_timer -= 1
            if self.purr_timer == 0: self.mood = "happy" if anim_state == "playing" else "calm"
        
        if self.surprise_timer > 0:
            self.surprise_timer -= 1
            if self.surprise_timer == 0: self.mood = "happy" if anim_state == "playing" else "calm"

        # Ear Twitching
        if random.random() < 0.01: self.ear_twitch_l = 3.0
        if random.random() < 0.01: self.ear_twitch_r = 3.0
        self.ear_twitch_l = max(0, self.ear_twitch_l - 0.5)
        self.ear_twitch_r = max(0, self.ear_twitch_r - 0.5)

        if anim_state == "playing":
            # Bouncier Bob
            cycle = (self.tick_count % 16) / 16.0
            self.head_bob = math.sin(cycle * math.pi * 2) * 2.5

            # Complex Tail
            self.tail_sway = (math.sin(self.tick_count * 0.2) * 8) + (math.sin(self.tick_count * 0.05) * 4)

            # Paws Swing (Alternating)
            self.paw_swing = math.sin(self.tick_count * 0.25) * 4.0

            # Happy Eyes
            self.is_blinking = True

            # Excited breathe
            self.breathe_scale = math.sin(self.tick_count * 0.12) * 1.8

        else: # Idle (and Paused)
            # Sleepy breathe
            self.breathe_scale = math.sin(self.tick_count * 0.04) * 0.8

            # Lazy Tail
            self.tail_sway = math.sin(self.tick_count * 0.05) * 4

            # Head steady
            self.head_bob = math.sin(self.tick_count * 0.02) * 0.5

            # Paws steady
            self.paw_swing = 0

            # Blink
            self.blink_timer += 1
            if self.blink_timer > 150:
                self.is_blinking = True
                if self.blink_timer > 158:
                    self.is_blinking = False
                    self.blink_timer = 0
            else:
                self.is_blinking = False

        if self.mood == "purring":
            self.head_bob += math.sin(self.tick_count * 0.5) * 1.0
            self.breathe_scale *= 1.5

        self.queue_draw()
        return True

    def draw_px(self, cr, x, y, w, h, color):
        """Draws a crisp rectangle."""
        cr.set_source_rgba(*color)
        cr.rectangle(x, y, w, h)
        cr.fill()
    
    def draw_heart(self, cr, x, y, s, alpha):
        """Draws a pixel heart."""
        cr.set_source_rgba(0.96, 0.76, 0.90, alpha) # Pink
        size = 2 * s
        cr.rectangle(x + size, y, size, size)
        cr.rectangle(x + 3*size, y, size, size)
        cr.rectangle(x, y + size, 5*size, 2*size)
        cr.rectangle(x + size, y + 3*size, 3*size, size)
        cr.rectangle(x + 2*size, y + 4*size, size, size)
        cr.fill()

    def draw_star(self, cr, x, y, s, alpha):
        """Draws a pixel star."""
        cr.set_source_rgba(0.98, 0.89, 0.69, alpha) # Yellow
        size = 2 * s
        cr.rectangle(x + 2*size, y, size, size)
        cr.rectangle(x + size, y + size, 3*size, size)
        cr.rectangle(x, y + 2*size, 5*size, size)
        cr.rectangle(x + size, y + 3*size, 3*size, size)
        cr.rectangle(x + 2*size, y + 4*size, size, size)
        cr.fill()

    def draw_cat(self, area, cr, w, h):
        S = 3 # Scale

        # Kath/Catppuccin Palette
        C_BLUE = (0.54, 0.70, 0.98, 1.0) # #89b4fa (Blue)
        C_LAVENDER = (0.70, 0.80, 1.0, 1.0) # #b4befe (Lavender)
        C_PINK = (0.96, 0.76, 0.90, 1.0) # #f5c2e7 (Pink)
        C_MAUVE = (0.80, 0.65, 0.97, 1.0) # #cba6f7 (Mauve)
        C_WHITE = (0.80, 0.84, 0.96, 1.0) # #cdd6f4 (Text) - warm white
        C_DARK = (0.11, 0.11, 0.18, 1.0) # #1e1e2e (Base)
        C_BLACK = (0.07, 0.07, 0.11, 1.0) # #11111b (Crust)

        cx = w / 2
        cy = h / 2

        # Wall / Ledge position
        wall_y = cy + 10 * S

        # --- DYNAMIC BODY CALCULATION ---
        margin = 30
        max_body_w = max(40 * S, w - (margin * 2) - (50 * S))

        # Center body rect
        body_x = (w - max_body_w) / 2
        body_y = wall_y - 12 * S

        # --- BACKGROUND DETAILS ---
        # Subtle Window/Shelf line
        cr.set_source_rgba(0.18, 0.18, 0.28, 0.3)
        cr.rectangle(0, wall_y - 40*S, w, 1*S)
        cr.fill()

        # --- WALL / LEDGE ---
        # Glow beneath cat
        cr.set_source_rgba(0.80, 0.65, 0.97, 0.2 + (self.wall_pulse * 0.1)) # Mauve glow
        cr.rectangle(0, wall_y, w, 8*S)
        cr.fill()

        # Drop Shadow
        cr.set_source_rgba(0.07, 0.07, 0.11, 0.3)
        cr.rectangle(body_x + 2*S, wall_y - 1*S, max_body_w, 2*S)
        cr.fill()

        self.draw_px(cr, 0, wall_y, w, 2*S, C_MAUVE)

        for i in range(0, int(w), int(12*S)):
            self.draw_px(cr, i, wall_y + 2*S, 1*S, 2*S, C_PINK)

        # --- TAIL ---
        tail_root_x = body_x + max_body_w - (5 * S)
        tail_root_y = wall_y - 8 * S

        for i in range(14): # Longer tail
            tx = tail_root_x + (i * S * 0.7)
            ty = tail_root_y + (i * S * 1.3)
            sway = math.sin(i * 0.4 + self.tick_count * 0.1) * (self.tail_sway/3)
            self.draw_px(cr, tx + sway, ty, 3*S, 3*S, C_LAVENDER)

        # --- BODY ---
        chest_lift = self.breathe_scale * S

        # Main Block
        self.draw_px(cr, body_x, body_y - chest_lift, max_body_w, 12*S + chest_lift, C_BLUE)
        # Shading
        self.draw_px(cr, body_x, wall_y - 2*S, max_body_w, 2*S, C_LAVENDER)

        # White Belly
        self.draw_px(cr, body_x + 5*S, body_y - chest_lift + 2*S, max_body_w - 10*S, 6*S, C_WHITE)

        # --- BACK LEGS ---
        haunch_x = body_x + max_body_w - (8 * S)
        haunch_y = body_y - chest_lift + 2 * S
        self.draw_px(cr, haunch_x, haunch_y, 6*S, 8*S, C_BLUE)
        self.draw_px(cr, haunch_x + 1*S, haunch_y + 2*S, 4*S, 4*S, C_WHITE)

        foot_x = haunch_x + 2*S
        foot_y = wall_y - 2*S
        self.draw_px(cr, foot_x, foot_y, 5*S, 3*S, C_WHITE)
        self.draw_px(cr, foot_x + 3*S, foot_y + 1*S, 2*S, 1*S, C_PINK) # Pink beans

        # --- FRONT PAWS ---
        # Left
        lp_x = body_x + 5 * S + self.paw_swing * S
        lp_y = wall_y
        self.draw_px(cr, lp_x, lp_y, 4*S, 6*S, C_WHITE)
        self.draw_px(cr, lp_x + 1*S, lp_y + 4*S, 2*S, 2*S, C_PINK)

        # Right
        rp_swing = -self.paw_swing if self.current_state == "playing" else 0
        rp_x = body_x + 15 * S + rp_swing * S
        rp_y = wall_y
        self.draw_px(cr, rp_x, rp_y, 4*S, 6*S, C_WHITE)
        self.draw_px(cr, rp_x + 1*S, rp_y + 4*S, 2*S, 2*S, C_PINK)

        # --- HEAD ---
        cr.save()
        head_base_x = body_x - 5 * S
        head_base_y = body_y - 5 * S
        cr.translate(0, self.head_bob)

        # Head Shape
        self.draw_px(cr, head_base_x, head_base_y, 24*S, 18*S, C_BLUE)

        # Ears
        self.draw_px(cr, head_base_x + 2*S, head_base_y - 6*S - self.ear_twitch_l, 6*S, 6*S, C_BLUE)
        self.draw_px(cr, head_base_x + 4*S, head_base_y - 4*S - self.ear_twitch_l, 2*S, 4*S, C_PINK)

        self.draw_px(cr, head_base_x + 16*S, head_base_y - 6*S - self.ear_twitch_r, 6*S, 6*S, C_BLUE)
        self.draw_px(cr, head_base_x + 18*S, head_base_y - 4*S - self.ear_twitch_r, 2*S, 4*S, C_PINK)

        # Headphones
        h_glow = C_PINK if self.current_state == "playing" else C_DARK
        self.draw_px(cr, head_base_x + 4*S, head_base_y - 7*S, 16*S, 3*S, C_DARK)
        self.draw_px(cr, head_base_x - 2*S, head_base_y + 2*S, 4*S, 10*S, C_DARK)
        self.draw_px(cr, head_base_x - 1*S, head_base_y + 4*S, 1*S, 6*S, h_glow) # Glow
        self.draw_px(cr, head_base_x + 22*S, head_base_y + 2*S, 4*S, 10*S, C_DARK)
        self.draw_px(cr, head_base_x + 24*S, head_base_y + 4*S, 1*S, 6*S, h_glow) # Glow

        # Face
        eye_y = head_base_y + 8*S
        eye_x_l = head_base_x + 6*S
        eye_x_r = head_base_x + 16*S
        
        # Look at mouse (subtle)
        look_x = (self.mouse_x - (w/2)) / (w/2) * 2*S
        look_y = (self.mouse_y - (h/2)) / (h/2) * 1*S

        if self.current_state == "playing" or self.is_blinking or self.mood == "purring":
             # ^ ^ style eyes for maximum uwu
             # Left
             self.draw_px(cr, eye_x_l + look_x, eye_y + look_y, 1*S, 1*S, C_BLACK)
             self.draw_px(cr, eye_x_l + 1*S + look_x, eye_y - 1*S + look_y, 2*S, 1*S, C_BLACK)
             self.draw_px(cr, eye_x_l + 3*S + look_x, eye_y + look_y, 1*S, 1*S, C_BLACK)

             # Right
             self.draw_px(cr, eye_x_r + look_x, eye_y + look_y, 1*S, 1*S, C_BLACK)
             self.draw_px(cr, eye_x_r + 1*S + look_x, eye_y - 1*S + look_y, 2*S, 1*S, C_BLACK)
             self.draw_px(cr, eye_x_r + 3*S + look_x, eye_y + look_y, 1*S, 1*S, C_BLACK)
        elif self.mood == "surprised":
             # Big round eyes
             self.draw_px(cr, eye_x_l, eye_y - 1*S, 3*S, 4*S, C_BLACK)
             self.draw_px(cr, eye_x_r + 1*S, eye_y - 1*S, 3*S, 4*S, C_BLACK)
        else:
             # Rounder eyes
             self.draw_px(cr, eye_x_l + 1*S + look_x, eye_y - 1*S + look_y, 2*S, 3*S, C_BLACK)
             self.draw_px(cr, eye_x_r + 1*S + look_x, eye_y - 1*S + look_y, 2*S, 3*S, C_BLACK)

        # Blush
        self.draw_px(cr, head_base_x + 4*S, head_base_y + 11*S, 4*S, 2*S, C_PINK)
        self.draw_px(cr, head_base_x + 17*S, head_base_y + 11*S, 4*S, 2*S, C_PINK)

        # Nose
        self.draw_px(cr, head_base_x + 11*S, head_base_y + 11*S, 2*S, 1*S, C_BLACK)

        cr.restore()
        
        # --- PARTICLES ---
        # Draw particles relative to head center (approx)
        head_center_x = head_base_x + 12*S
        head_center_y = head_base_y + 6*S
        
        for p in self.particles:
            px = head_center_x + p[0]*S
            py = head_center_y + p[1]*S
            alpha = 1.0 - (p[2] / 100.0)
            if p[3] == "heart":
                self.draw_heart(cr, px, py, 1*S, alpha)
            elif p[3] == "star":
                self.draw_star(cr, px, py, 1*S, alpha)
            else:
                # Small note square
                cr.set_source_rgba(0.80, 0.65, 0.97, alpha) # Mauve
                cr.rectangle(px, py, 3*S, 3*S)
                cr.fill()

class SpectrumVisualizer(Gtk.Box):
    """A physics-based spectrum visualizer simulation (Gravity + Beat)."""
    def __init__(self, bars=28):
        super().__init__(orientation=Gtk.Orientation.HORIZONTAL, spacing=3)
        self.set_size_request(-1, 50)
        self.bars = []
        self.values = [0.0] * bars
        # velocity for falling effect
        self.velocities = [0.0] * bars
        self.tick_count = 0

        for _ in range(bars):
            vb = Gtk.LevelBar()
            vb.set_orientation(Gtk.Orientation.VERTICAL)
            vb.set_inverted(True)
            vb.set_mode(Gtk.LevelBarMode.CONTINUOUS)
            vb.set_min_value(0)
            vb.set_max_value(1)
            vb.set_hexpand(True)
            vb.add_css_class("vis-bar")
            self.append(vb)
            self.bars.append(vb)

    def update(self, is_playing):
        if not is_playing:
            for i, bar in enumerate(self.bars):
                # Simple linear decay
                self.values[i] = max(0, self.values[i] - 0.05)
                bar.set_value(self.values[i])
            return True

        self.tick_count += 0.25

        beat_trigger = math.sin(self.tick_count * 3) > 0.8

        for i in range(len(self.bars)):
            self.velocities[i] -= 0.04
            center_bias = 1.0 - (abs(i - len(self.bars)/2) / (len(self.bars)/2))
            energy = random.random()

            if beat_trigger and energy > 0.6:
                kick = energy * center_bias * 0.6
                self.velocities[i] = max(self.velocities[i], kick)

            sustained = (math.sin(self.tick_count + i * 0.5) + 1) / 2 * 0.1
            self.velocities[i] += sustained * 0.1

            self.values[i] += self.velocities[i]

            if self.values[i] < 0:
                self.values[i] = 0
                self.velocities[i] = 0

            if self.values[i] > 1.0:
                self.values[i] = 1.0
                self.velocities[i] = -0.1

            self.bars[i].set_value(self.values[i])

        return True
