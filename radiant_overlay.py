#!/usr/bin/env python3
"""
Radiant Hand Overlay - Ultra Performance Real-time Interactive Visualizer
Technologies: OpenCV, MediaPipe Hands, Pygame, NumPy

A highly polished, 60 FPS cyberpunk/retro-futuristic hand visualizer. This script captures 
a camera stream, extracts hand landmarks, blends them dynamically using layered additive 
translucency, emits kinetic glowing energy particles, and creates symbiotic bridges 
connecting your hands in 2D space.
"""

import sys
import math
import time
import random
import numpy as np

# Error-tolerant imports for a robust, user-friendly desktop experience
try:
    import cv2
except ImportError:
    print("Error: OpenCV is not installed. Run 'pip install opencv-python'")
    sys.exit(1)

try:
    import pygame
except ImportError:
    print("Error: Pygame is not installed. Run 'pip install pygame'")
    sys.exit(1)

try:
    import mediapipe as mp
except ImportError:
    print("Error: MediaPipe is not installed. Run 'pip install mediapipe'")
    sys.exit(1)

# Initialize Pygame and Mixer
pygame.init()
pygame.display.set_caption("Radiant Hand Overlay (Python Lab)")

# --- CONFIGURATION & GRAPHICS DEFAULTS ---
TARGET_FPS = 60
DEFAULT_WIDTH = 1024
DEFAULT_HEIGHT = 768

# Neon-Cyberpunk Themes
THEMES = {
    "BIOLUMINESCENT": {
        "cyan": (0, 240, 255),
        "magenta": (255, 0, 180),
        "white_hot": (255, 255, 255),
        "plasma_yellow": (255, 255, 0)
    },
    "MATRIX": {
        "cyan": (0, 255, 120),
        "magenta": (0, 150, 255),
        "white_hot": (220, 255, 220),
        "plasma_yellow": (200, 255, 0)
    },
    "SOLAR": {
        "cyan": (255, 90, 0),
        "magenta": (255, 0, 100),
        "white_hot": (255, 230, 200),
        "plasma_yellow": (255, 255, 100)
    }
}


# --- PARTICLE EMITTER ENGINE ---
class Particle:
    def __init__(self, x, y, vx, vy, color):
        self.x = x
        self.y = y
        self.vx = vx + random.uniform(-1.0, 1.0)
        self.vy = vy - random.uniform(1.0, 3.0)  # Float upward naturally
        self.color = color
        self.life = 1.0  # Percentage of life left (1.0 -> 0.0)
        self.decay = random.uniform(0.015, 0.03)  # Fade speed
        self.size = random.uniform(3.0, 7.0)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += random.uniform(-0.05, 0.02)  # Slight organic float drift
        self.vx += random.uniform(-0.2, 0.2)
        self.life -= self.decay
        if self.life < 0:
            self.life = 0

    def draw(self, surface, glow_surface):
        if self.life <= 0:
            return
        
        alpha = int(self.life * 255)
        # Scale color by current intensity
        r = int(self.color[0] * self.life)
        g = int(self.color[1] * self.life)
        b = int(self.color[2] * self.life)
        
        current_size = max(1.0, self.size * self.life)
        
        # Additive bloom drawing
        # Outer faint glow ring
        glow_radius = int(current_size * 3.5)
        if glow_radius > 1:
            pygame.draw.circle(glow_surface, (r // 5, g // 5, b // 5, alpha // 4), (int(self.x), int(self.y)), glow_radius)
        # Core sharp point
        pygame.draw.circle(surface, (r, g, b), (int(self.x), int(self.y)), int(current_size))


# --- LANDMARK COORDINATE SMOOTHING FILTER ---
class CoordinateSmoother:
    """Uses a historical moving-average filter to eliminate high-frequency jitter."""
    def __init__(self, history_len=4):
        self.history_len = history_len
        # Key: hand_index (0 or 1), Value: dict of landmark_idx -> list of numpy coordinates
        self.history = {0: {}, 1: {}}

    def smooth(self, hand_idx, landmark_idx, raw_coords):
        if landmark_idx not in self.history[hand_idx]:
            self.history[hand_idx][landmark_idx] = []
        
        history_list = self.history[hand_idx][landmark_idx]
        history_list.append(np.array(raw_coords, dtype=float))
        
        # Constrain length to history window
        if len(history_list) > self.history_len:
            history_list.pop(0)
            
        # Calculate sliding mean coordinates
        return np.mean(history_list, axis=0)

    def reset_hand(self, hand_idx):
        if hand_idx in self.history:
            self.history[hand_idx].clear()


# --- GRACEFUL FALLBACK SIMULATION MESH ---
class DriftingConstellation:
    """
    Renders beautiful kinetic dummy hands that drift automatically in sinusoidal loops 
    when no camera or manual tracking feed is available.
    """
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.start_time = time.time()

    def get_simulated_hands(self):
        t = time.time() - self.start_time
        # Generate coordinates for up to two simulated hand rigs drifting across the screen
        hands_data = []
        
        # Simulated Hand 1 Loop (Left side hovering)
        center1_x = self.width * 0.3 + math.sin(t * 0.4) * 80
        center1_y = self.height * 0.5 + math.cos(t * 0.6) * 60
        hands_data.append(self._generate_hand_rig(center1_x, center1_y, scale=180, angle=t*0.2))

        # Simulated Hand 2 Loop (Right side hovering)
        center2_x = self.width * 0.7 + math.cos(t * 0.5 + 2.0) * 80
        center2_y = self.height * 0.5 + math.sin(t * 0.7 + 1.0) * 60
        hands_data.append(self._generate_hand_rig(center2_x, center2_y, scale=170, angle=-t*0.15 + math.pi))
        
        return hands_data

    def _generate_hand_rig(self, cx, cy, scale, angle):
        # Generates a realistic set of 21 landmark offsets matching the human hand skeleton skeleton layout
        landmarks = np.zeros((21, 2))
        
        # Coordinate offsets mimicking palm, fingers, knuckles
        # 0: Wrist
        landmarks[0] = [0.0, 0.4]
        # Thumb
        landmarks[1] = [-0.15, 0.2]
        landmarks[2] = [-0.25, 0.05]
        landmarks[3] = [-0.3, -0.05]
        landmarks[4] = [-0.34, -0.12]
        # Index
        landmarks[5] = [-0.12, 0.0]
        landmarks[6] = [-0.15, -0.15]
        landmarks[7] = [-0.17, -0.28]
        landmarks[8] = [-0.19, -0.38]
        # Middle
        landmarks[9] = [-0.02, -0.03]
        landmarks[10] = [-0.03, -0.2]
        landmarks[11] = [-0.04, -0.34]
        landmarks[12] = [-0.05, -0.46]
        # Ring
        landmarks[13] = [0.08, -0.07]
        landmarks[14] = [0.09, -0.22]
        landmarks[15] = [0.1, -0.34]
        landmarks[16] = [0.11, -0.44]
        # Pinky
        landmarks[17] = [0.18, -0.14]
        landmarks[18] = [0.2, -0.25]
        landmarks[19] = [0.21, -0.34]
        landmarks[20] = [0.22, -0.42]

        # Rotate and translate relative to the center and size scale
        rot_mat = np.array([
            [math.cos(angle), -math.sin(angle)],
            [math.sin(angle),  math.cos(angle)]
        ])
        
        for i in range(21):
            rotated = np.dot(rot_mat, landmarks[i])
            landmarks[i] = [cx + rotated[0] * scale, cy + rotated[1] * scale]
            
        return landmarks


# --- THE MAIN VISUALIZATION APPLICATION CLASS ---
class RadiantHandOverlayApp:
    def __init__(self):
        # Setup Pygame screen (double buffered, hardware accelerated, resizable)
        self.width = DEFAULT_WIDTH
        self.height = DEFAULT_HEIGHT
        self.screen = pygame.display.set_mode((self.width, self.height), pygame.DOUBLEBUF | pygame.RESIZABLE | pygame.HWSURFACE)
        self.clock = pygame.time.Clock()
        
        # Glow offscreen buffer
        self.glow_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        
        # Camera Initial Setup
        self.cam_id = 0
        self.cap = None
        self.camera_active = False
        self.try_initialize_camera()

        # MediaPipe Hands pipeline setup
        self.mp_hands = mp.solutions.hands
        self.hands_detector = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=2,
            min_detection_confidence=0.55,
            min_tracking_confidence=0.55
        )

        # Kinetic and Interactive State tracking
        self.smoother = CoordinateSmoother(history_len=4)
        self.particles = []
        self.current_theme_name = "BIOLUMINESCENT"
        self.show_debug_overlays = True
        self.fingertip_indices = [4, 8, 12, 16, 20]
        
        # Velocity vectors tracking to eject particles with kinetic inertia
        self.prev_fingertip_pos = {0: {}, 1: {}}
        self.constellation = DriftingConstellation(self.width, self.height)

    def try_initialize_camera(self):
        """Attempts to access the webcam gracefully without blocking execution."""
        try:
            self.cap = cv2.VideoCapture(self.cam_id)
            if self.cap.isOpened():
                # Request favorable high FPS resolution stream properties from drivers
                self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                self.camera_active = True
                print(f"Success: Camera Device ID {self.cam_id} initialized successfully.")
            else:
                print(f"Warning: Camera ID {self.cam_id} is busy or unavailable. Engaging Standby Constellation Mode.")
                self.camera_active = False
        except Exception as e:
            print(f"Exception initializing camera: {e}. Engaging Standby Mode.")
            self.camera_active = False

    def draw_glowing_line(self, start, end, base_color, current_pulse_width):
        """
        Renders a stunning glowing visual segment using a multi-pass layered approach.
        Draws deep-bloom translucent lines on self.glow_surface to form an intense radiant halo, 
        capped by a sharp high-intensity white-hot core on the primary screen.
        """
        sx, sy = int(start[0]), int(start[1])
        ex, ey = int(end[0]), int(end[1])
        
        # Bound coordinates to avoid crashing surface canvas sizes
        if not (0 <= sx < self.width and 0 <= sy < self.height and 0 <= ex < self.width and 0 <= ey < self.height):
            return

        # Prepare layer compositions
        r, g, b = base_color
        
        # Outer faint cloud glow path (Wide, highly transparent)
        pygame.draw.line(self.glow_surface, (r // 6, g // 6, b // 6, 25), (sx, sy), (ex, ey), int(current_pulse_width * 3.5))
        # Mid core neon path (Slightly narrower, denser opacity)
        pygame.draw.line(self.glow_surface, (r // 2, g // 2, b // 2, 75), (sx, sy), (ex, ey), int(current_pulse_width * 1.8))
        # Inner blazing core path (Crisp, drawn directly to screen for maximum sharpness)
        pygame.draw.line(self.screen, (245, 250, 255), (sx, sy), (ex, ey), max(2, int(current_pulse_width * 0.5)))

    def process_frame(self):
        # Prepare background: capture frame OR render dynamic cyber-mesh if camera is absent
        frame_surface = None
        
        if self.camera_active and self.cap:
            ret, frame = self.cap.read()
            if ret:
                # Mirror horizontally for natural, intuitive self-feedback interactive interaction
                frame = cv2.flip(frame, 1)
                # Convert OpenCV BGR to Pygame RGB
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                
                # Transform OpenCV frame size into native Pygame window size smoothly
                frame_surf_raw = pygame.image.frombuffer(frame.tostring() or frame.tobytes(), (frame.shape[1], frame.shape[2] or 3 if hasattr(frame, 'shape') else frame.shape[1]), 'RGB')
                frame_surface = pygame.transform.smoothscale(frame_surf_raw, (self.width, self.height))
            else:
                self.camera_active = False
                print("Camera feed lost. Dropping back to simulated constellation mode.")

        # If camera not operating, clear to deep spatial gradient
        if frame_surface is None:
            self.screen.fill((8, 12, 28))
            # Subtly draw a wireframe grid to evoke a retro holodeck blueprint grid
            grid_spacing = 60
            grid_color = (15, 23, 42)
            for x in range(0, self.width, grid_spacing):
                pygame.draw.line(self.screen, grid_color, (x, 0), (x, self.height), 1)
            for y in range(0, self.height, grid_spacing):
                pygame.draw.line(self.screen, grid_color, (0, y), (self.width, y), 1)
        else:
            self.screen.blit(frame_surface, (0, 0))

        # Reset alpha bloom buffer
        self.glow_surface.fill((0, 0, 0, 0))

        # Time-based oscillators for organic electrical plasma pulses
        t_sec = time.time()
        pulse_width = 6.0 + 3.0 * math.sin(t_sec * 8.0)
        
        theme = THEMES[self.current_theme_name]
        detected_hands_coords = []

        # --- EXTRACT HAND SEGMENTS ---
        if self.camera_active and self.cap:
            # Analyze frame via MediaPipe (requires RGB image)
            # Reacquire cropped or scaled frame to feed detector
            ret, frame_mini = self.cap.read()
            if ret:
                frame_rgb = cv2.cvtColor(cv2.flip(frame_mini, 1), cv2.COLOR_BGR2RGB)
                results = self.hands_detector.process(frame_rgb)
                
                if results.multi_hand_landmarks:
                    for idx, hand_lms in enumerate(results.multi_hand_landmarks):
                        if idx >= 2:
                            break # Support maximum dual hand layout
                        
                        raw_hand_coords = []
                        for lm in hand_lms.landmark:
                            # Map landmark float space [0.0 - 1.0] to custom frame width/height
                            px = lm.x * self.width
                            py = lm.y * self.height
                            raw_hand_coords.append([px, py])
                        
                        # Apply coordinate smoothing filter to avoid tracking jitter
                        smooth_hand = []
                        for lm_idx, rc in enumerate(raw_hand_coords):
                            sc = self.smoother.smooth(idx, lm_idx, rc)
                            smooth_hand.append(sc)
                            
                        detected_hands_coords.append(np.array(smooth_hand))
                else:
                    # Clean the smoothing buffers if hands disappear to prevent tracking snap artifacts
                    self.smoother.reset_hand(0)
                    self.smoother.reset_hand(1)
        else:
            # Camera missing: Generate simulated dynamic vector hands drifting
            detected_hands_coords = self.constellation.get_simulated_hands()

        # Capture dynamic tracking indicators
        hand_count = len(detected_hands_coords)
        
        # Shifting base color selection based on hands moving closer
        current_cyan = theme["cyan"]
        current_magenta = theme["magenta"]
        
        proximity_factor = 0.0 # 1.0 when index fingers touch, 0.0 when distant
        
        # Calculate distance-dependent speed shifts if exactly two hands exist
        if hand_count == 2:
            left_index = detected_hands_coords[0][8]
            right_index = detected_hands_coords[1][8]
            dist = math.hypot(left_index[0] - right_index[0], left_index[1] - right_index[1])
            max_dist_threshold = self.width * 0.45
            proximity_factor = max(0.0, 1.0 - (dist / max_dist_threshold))
            
            # Intensify coloring as fingers touch
            if proximity_factor > 0.6:
                # Fast blend toward white-hot plasma yellow
                blend = (proximity_factor - 0.6) / 0.4
                current_cyan = self._lerp_color(theme["cyan"], theme["plasma_yellow"], blend)
                current_magenta = self._lerp_color(theme["magenta"], theme["white_hot"], blend)

        # --- DRAW HAND SKELETONS & EMIT PARTICLES ---
        skeleton_connections = [
            # Wrist connector
            (0, 1), (1, 2), (2, 3), (3, 4), # Thumb
            (0, 5), (5, 6), (6, 7), (7, 8), # Index
            (0, 9), (9, 10), (10, 11), (11, 12), # Middle
            (0, 13), (13, 14), (14, 15), (15, 16), # Ring
            (0, 17), (17, 18), (18, 19), (19, 20), # Pinky
            # Palm base bridges
            (5, 9), (9, 13), (13, 17)
        ]

        for hand_idx, landmarks in enumerate(detected_hands_coords):
            # Theme assigning: hand 0 gets cyber cyan palette, hand 1 gets magenta flare
            base_col = current_cyan if hand_idx == 0 else current_magenta
            
            # Draw intra-hand structural bonds
            for start_idx, end_idx in skeleton_connections:
                p1, p2 = landmarks[start_idx], landmarks[end_idx]
                # Modulate line thickness dynamically using the sin clock
                line_pulse = pulse_width + 1.0 * math.sin(landmarks[start_idx][0]*0.05 + t_sec*10)
                self.draw_glowing_line(p1, p2, base_col, line_pulse)

            # Draw radiant outer hand bridge: Thumb -> Index -> Middle -> Ring -> Pinky tips
            tip_chain = [4, 8, 12, 16, 20]
            for c_idx in range(len(tip_chain) - 1):
                p_start = landmarks[tip_chain[c_idx]]
                p_end = landmarks[tip_chain[c_idx + 1]]
                self.draw_glowing_line(p_start, p_end, base_col, pulse_width * 0.75)

            # Emit particles from fingertips dynamically with movement velocity
            for tip_enum, tip_idx in enumerate(self.fingertip_indices):
                tip_pos = landmarks[tip_idx]
                
                # Compute velocity vectors
                vx, vy = 0.0, 0.0
                if hand_idx in self.prev_fingertip_pos and tip_idx in self.prev_fingertip_pos[hand_idx]:
                    old_pos = self.prev_fingertip_pos[hand_idx][tip_idx]
                    vx = (tip_pos[0] - old_pos[0]) * 0.25
                    vy = (tip_pos[1] - old_pos[1]) * 0.25
                
                # Cache position
                self.prev_fingertip_pos[hand_idx][tip_idx] = tip_pos
                
                # Particle spawning rate modulated by hand speed and proximity
                spawn_roll = random.uniform(0.0, 1.0)
                speed_mag = math.hypot(vx, vy)
                spawn_chance = 0.35 + min(0.6, speed_mag * 0.1) + (proximity_factor * 0.2)
                
                if spawn_roll < spawn_chance:
                    # Choose a shimmering shade for fingertip sparks
                    spark_color = current_cyan if hand_idx == 0 else current_magenta
                    self.particles.append(Particle(tip_pos[0], tip_pos[1], vx, vy, spark_color))

        # --- DRAW BI-HAND SYMPATHY (UNIVERSAL BRIDGE) ---
        if hand_count == 2:
            left_hand = detected_hands_coords[0]
            right_hand = detected_hands_coords[1]
            
            # Form electrical bolts connecting respective fingers when hands are near
            connector_tips = [8, 12, 16, 20] # Index, Middle, Ring, Pinky
            for t_idx in connector_tips:
                p_left = left_hand[t_idx]
                p_right = right_hand[t_idx]
                
                # Check proximity threshold (e.g. 350 pixels)
                dist_tips = math.hypot(p_left[0] - p_right[0], p_left[1] - p_right[1])
                proximity_threshold = self.width * 0.4
                
                if dist_tips < proximity_threshold:
                    # Draw electrical plasma arcs between hands
                    # Interpolate color between cyan & magenta (forming spectacular purple/white arcs)
                    arc_color = self._lerp_color(current_cyan, current_magenta, 0.5)
                    line_factor = (1.0 - (dist_tips / proximity_threshold)) * 8.0
                    
                    # Generate jittering organic vertices along the bridge to look like a bolts of electricity
                    steps = 8
                    points = []
                    for s in range(steps + 1):
                        lerp_val = s / float(steps)
                        px = p_left[0] + (p_right[0] - p_left[0]) * lerp_val
                        py = p_left[1] + (p_right[1] - p_left[1]) * lerp_val
                        
                        # Add wild geometric noise perpendicular to the connection direction except at endpoints
                        if 0 < s < steps:
                            noise_range = (1.0 - (dist_tips / proximity_threshold)) * 25.0
                            px += random.uniform(-noise_range, noise_range)
                            py += random.uniform(-noise_range, noise_range)
                        points.append((px, py))
                        
                    # Draw segments of the bolt
                    for s in range(steps):
                        self.draw_glowing_line(points[s], points[s+1], arc_color, line_factor + random.uniform(-1, 2))

        # --- UPDATE & DRAW PARTICLES ---
        # Update in-tact particles, pruning faded ones
        self.particles = [p for p in self.particles if p.life > 0]
        for p in self.particles:
            p.update()
            p.draw(self.screen, self.glow_surface)

        # --- BLIT ADDITIVE GLOW SURFACE CANVAS ---
        # Use blending flags for genuine CRT bloom rendering
        self.screen.blit(self.glow_surface, (0, 0), special_flags=pygame.BLEND_RGBA_ADD)

        # --- DRAW HUD & CONSOLE SUMMARY OVERLAYS ---
        if self.show_debug_overlays:
            self._draw_hud(hand_count)

    def _lerp_color(self, c1, c2, factor):
        """Linearly interpolates colors."""
        factor = max(0.0, min(1.0, factor))
        return (
            int(c1[0] + (c2[0] - c1[0]) * factor),
            int(c1[1] + (c2[1] - c1[1]) * factor),
            int(c1[2] + (c2[2] - c1[2]) * factor),
        )

    def _draw_hud(self, hand_count):
        """Renders rich HUD stats matching design constraints with space styling."""
        # Top Header Console overlay
        font_main = pygame.font.SysFont("Courier New", 14, bold=True)
        
        # Color palettes definitions for lines
        hud_bg = pygame.Surface((self.width, 42), pygame.SRCALPHA)
        hud_bg.fill((8, 12, 28, 180))
        self.screen.blit(hud_bg, (0, 0))
        pygame.draw.line(self.screen, (0, 240, 255, 60), (0, 42), (self.width, 42), 1)

        # Draw system indicators
        mode_text = "CAMERA MODE: ACTIVE" if self.camera_active else "STANDBY MODE: BLUEPRINT CONSTELLATION ACTIVE"
        fps_str = f"FPS: {int(self.clock.get_fps())}"
        hand_str = f"TRACKED HANDS: {hand_count}/2"
        p_str = f"KINETIC SPARKS: {len(self.particles)}"
        theme_str = f"PALETTE: {self.current_theme_name} [TAB TO CYCLE]"

        sep = " | "
        combined_hud = f"{mode_text}{sep}{fps_str}{sep}{hand_str}{sep}{p_str}{sep}{theme_str}"
        text_surface = font_main.render(combined_hud, True, (0, 240, 255))
        self.screen.blit(text_surface, (16, 14))

        # Bottom Instructions Row
        btm_bg = pygame.Surface((self.width, 30), pygame.SRCALPHA)
        btm_bg.fill((8, 12, 28, 180))
        self.screen.blit(btm_bg, (0, self.height - 30))
        pygame.draw.line(self.screen, (0, 240, 255, 60), (0, self.height - 30), (self.width, self.height - 30), 1)
        
        help_str = "KEYS: [TAB] Shifting Themes | [H] Hide UI Labels | [C] Try Camera Reconnect | [ESC] Shutdown App"
        help_surface = font_main.render(help_str, True, (150, 180, 200))
        self.screen.blit(help_surface, (16, self.height - 22))

    def run(self):
        """Primary process event and display clock loop."""
        running = True
        themes_list = list(THEMES.keys())
        theme_idx = 0
        
        print("\n=== RADIANT HAND OVERLAY ENGINE ONLINE ===")
        print("Control Keys:")
        print("  [TAB] - Cycle Cyber Neon Color Palettes")
        print("  [H]   - Toggle HUD Label Text Overlays")
        print("  [C]   - Attempt Webcam Capture Reconnect")
        print("  [ESC] - Shutdown Application Safely")
        print("==========================================\n")

        while running:
            # Throttle loop to lock target frame rate
            self.clock.tick(TARGET_FPS)
            
            # --- EVENT PROCESSING ---
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.VIDEORESIZE:
                    self.width, self.height = event.w, event.h
                    self.screen = pygame.display.set_mode((self.width, self.height), pygame.DOUBLEBUF | pygame.RESIZABLE | pygame.HWSURFACE)
                    self.glow_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
                    self.constellation = DriftingConstellation(self.width, self.height)
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_TAB:
                        theme_idx = (theme_idx + 1) % len(themes_list)
                        self.current_theme_name = themes_list[theme_idx]
                        print(f"Color Theme Shifting: {self.current_theme_name}")
                    elif event.key == pygame.K_h:
                        self.show_debug_overlays = not self.show_debug_overlays
                    elif event.key == pygame.K_c:
                        print("Attempting to reconnect and query user webcam device...")
                        if self.cap:
                            self.cap.release()
                        self.try_initialize_camera()

            # Render calculations
            self.process_frame()
            
            # Swap buffers
            pygame.display.flip()

        # Clean exit release bindings
        print("Shutting down tracker. Wrapping structures...")
        if self.cap:
            self.cap.release()
        pygame.quit()
        sys.exit(0)


if __name__ == "__main__":
    app_instance = RadiantHandOverlayApp()
    app_instance.run()
