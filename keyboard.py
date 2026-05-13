import pygame
import time
from utils import tts_engine

keyboard_layout = [
    ["1", "2", "3", "4", "5", "6", "7", "8", "9", "0"],
    ["Q", "W", "E", "R", "T", "Y", "U", "I", "O", "P"],
    ["A", "S", "D", "F", "G", "H", "J", "K", "L"],
    ["Z", "X", "C", "V", "B", "N", "M"],
    ["SPACE", "BACK", "ENTER", "SPEAK"]
]

class SmartKeyboard:
    def __init__(self, width=1280, height=720):
        self.width = width
        self.height = height
        
        # Color Palette - Glassmorphism UI
        self.key_bg_color = (40, 45, 55, 200) # Alpha channel for translucent glass effect
        self.key_border_color = (100, 105, 120, 255)
        self.highlight_color = (255, 100, 100, 255)
        self.glow_color = (255, 100, 100, 100)
        self.text_color = (255, 255, 255)
        
        pygame.font.init()
        # Fallback to default if segoeui is missing
        try:
            self.font = pygame.font.SysFont("segoeui", 32, bold=True)
            self.large_font = pygame.font.SysFont("segoeui", 48, bold=True)
        except:
            self.font = pygame.font.Font(None, 40)
            self.large_font = pygame.font.Font(None, 60)
            
        self.typed_text = ""
        self.cursor_x = width // 2
        self.cursor_y = height // 2
        
        self.last_save_time = time.time()
        self.auto_save_interval = 10.0 # Time-based auto save interval (seconds)
        
        # Attach to Microsoft Word instance
        try:
            import win32com.client
            self.word_app = win32com.client.Dispatch("Word.Application")
        except Exception as e:
            self.word_app = None
            print(f"[WARNING] MS Word COM linkage failed: {e}")
            
        # Head mapping sensitivity tuning
        self.pitch_range = [-15, 10]
        self.yaw_range = [-20, 20]
        
        self.keys_geometry = []
        self._calculate_geometry()
        
    def _calculate_geometry(self):
        # Top bar layout
        # ESC button (Top Left)
        self.esc_rect = pygame.Rect(30, 30, 120, 80)
        
        # PIP reserved area (Top Right)
        pip_width = int(self.width / 3.5)
        pip_x = self.width - pip_width - 30
        
        # Text Display Box (Center Top)
        self.display_rect = pygame.Rect(170, 30, pip_x - 170 - 20, 80)
        
        start_y = max(180, int(self.height / 3.5) + 50)  # Start keyboard below PIP
        row_height = (self.height - start_y - 20) // 5
        margin = 15
        
        for r_idx, row in enumerate(keyboard_layout):
            row_keys = []
            num_keys = len(row)
            key_width = (self.width - (num_keys + 1) * margin) // num_keys
            y = start_y + r_idx * row_height
            
            for k_idx, key in enumerate(row):
                if len(row) < 10:
                    padding = (self.width - (num_keys * key_width + (num_keys-1) * margin)) // 2
                    x_pos = padding + k_idx * (key_width + margin)
                else:
                    x_pos = margin + k_idx * (key_width + margin)
                
                row_keys.append((pygame.Rect(x_pos, y, key_width, row_height - margin), key))
            self.keys_geometry.append(row_keys)

    def draw(self, surface, pip_surface=None):
        # Create a translucent surface for UI drawing
        ui_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        
        # Draw ESC Button
        esc_hovered = self.esc_rect.collidepoint(self.cursor_x, self.cursor_y)
        if esc_hovered:
            pygame.draw.rect(ui_surface, self.glow_color, self.esc_rect.inflate(10, 10), border_radius=15)
            pygame.draw.rect(ui_surface, (255, 50, 50, 255), self.esc_rect, border_radius=10)
        else:
            pygame.draw.rect(ui_surface, (150, 50, 50, 200), self.esc_rect, border_radius=10)
            pygame.draw.rect(ui_surface, self.key_border_color, self.esc_rect, width=2, border_radius=10)
        
        esc_text = self.font.render("ESC", True, self.text_color)
        esc_text_rect = esc_text.get_rect(center=self.esc_rect.center)
        ui_surface.blit(esc_text, esc_text_rect)

        # Draw Text Display block (Glassmorphism card)
        pygame.draw.rect(ui_surface, (30, 35, 40, 230), self.display_rect, border_radius=20)
        pygame.draw.rect(ui_surface, self.key_border_color, self.display_rect, width=2, border_radius=20)
        text_surf = self.large_font.render(self.typed_text, True, self.text_color)
        
        # Clip text if it's too long
        text_clip_rect = text_surf.get_rect()
        if text_clip_rect.width > self.display_rect.width - 40:
            text_surf = text_surf.subsurface((text_clip_rect.width - (self.display_rect.width - 40), 0, self.display_rect.width - 40, text_clip_rect.height))
        ui_surface.blit(text_surf, (self.display_rect.x + 20, self.display_rect.y + 15))
        
        # Determine hovered key algebraically
        hovered_key = None
        for row in self.keys_geometry:
            for rect, text in row:
                if rect.collidepoint(self.cursor_x, self.cursor_y):
                    hovered_key = (rect, text)
                    break
                    
        # Draw Keys
        for row in self.keys_geometry:
            for rect, text in row:
                is_hovered = (hovered_key and hovered_key[0] == rect)
                
                if is_hovered:
                    # Outer Glow effect
                    glow_rect = rect.inflate(20, 20)
                    pygame.draw.rect(ui_surface, self.glow_color, glow_rect, border_radius=25)
                    # Solid brightly colored button inside
                    pygame.draw.rect(ui_surface, self.highlight_color, rect, border_radius=15)
                    text_color = (255, 255, 255)
                else:
                    # Normal translucent button
                    pygame.draw.rect(ui_surface, self.key_bg_color, rect, border_radius=15)
                    pygame.draw.rect(ui_surface, self.key_border_color, rect, width=2, border_radius=15)
                    text_color = self.text_color
                
                # Render text centrally
                font_to_use = self.font if len(text) > 1 else self.large_font
                key_text_surf = font_to_use.render(text, True, text_color)
                text_rect = key_text_surf.get_rect(center=rect.center)
                ui_surface.blit(key_text_surf, text_rect)
                
        # Draw Webcam PIP in top right
        if pip_surface:
            pip_rect = pip_surface.get_rect(topright=(self.width - 30, 30))
            # Border for PIP
            pygame.draw.rect(ui_surface, self.highlight_color, pip_rect.inflate(6, 6), width=3, border_radius=10)
            ui_surface.blit(pip_surface, pip_rect)

        # Draw Cursor Crosshair (Anti-aliased)
        pygame.draw.circle(ui_surface, (0, 255, 100, 200), (int(self.cursor_x), int(self.cursor_y)), 15)
        pygame.draw.circle(ui_surface, (255, 255, 255, 255), (int(self.cursor_x), int(self.cursor_y)), 15, 2)
        
        # Blit translucent UI over main PyGame surface
        surface.blit(ui_surface, (0, 0))

    def update_cursor(self, pitch, yaw):
        # Time-based auto save
        if time.time() - self.last_save_time > self.auto_save_interval:
            if hasattr(self, 'word_app') and self.word_app:
                try:
                    self.word_app.ActiveDocument.Save()
                except Exception as e:
                    pass
            self.last_save_time = time.time()

        yaw_clipped = max(min(yaw, self.yaw_range[1]), self.yaw_range[0])
        yaw_norm = (yaw_clipped - self.yaw_range[0]) / (self.yaw_range[1] - self.yaw_range[0])
        # Map Yaw standard direction
        target_x = yaw_norm * self.width
        
        pitch_clipped = max(min(pitch, self.pitch_range[1]), self.pitch_range[0])
        pitch_norm = (pitch_clipped - self.pitch_range[0]) / (self.pitch_range[1] - self.pitch_range[0])
        target_y = pitch_norm * self.height 

        # Smooth cursor targeting (Exponential Moving Average)
        alpha = 0.2
        self.cursor_x = self.cursor_x + alpha * (target_x - self.cursor_x)
        self.cursor_y = self.cursor_y + alpha * (target_y - self.cursor_y)
        
        # Clamp to screen boundaries
        self.cursor_x = max(0, min(self.width, self.cursor_x))
        self.cursor_y = max(0, min(self.height, self.cursor_y))

    def select_current_key(self):
        if self.esc_rect.collidepoint(self.cursor_x, self.cursor_y):
            return "ESC"

        hovered_k = None
        for row in self.keys_geometry:
            for rect, text in row:
                if rect.collidepoint(self.cursor_x, self.cursor_y):
                    hovered_k = text
                    break
        
        if not hovered_k:
            return None

        key = hovered_k
        
        if key == "SPACE":
            # Speak the completed word
            words = self.typed_text.strip().split(" ")
            if words and words[-1]:
                tts_engine.speak(words[-1])
            else:
                tts_engine.speak("Space")
                
            self.typed_text += " "
            if hasattr(self, 'word_app') and self.word_app:
                try:
                    self.word_app.Selection.TypeText(" ")
                    self.word_app.ActiveDocument.Save()
                    self.last_save_time = time.time()
                except Exception as e:
                    print(f"[WARNING] Word COM error: {e}")
        elif key == "BACK":
            self.typed_text = self.typed_text[:-1]
            if hasattr(self, 'word_app') and self.word_app:
                try:
                    self.word_app.Selection.TypeBackspace()
                except Exception as e:
                    print(f"[WARNING] Word COM error: {e}")
            tts_engine.speak("Backspace")
        elif key == "ENTER" or key == "SPEAK":
            if self.typed_text.strip():
                if key == "SPEAK":
                    tts_engine.speak(self.typed_text)
                elif key == "ENTER":
                    tts_engine.speak("Enter Selected")
                
                # Typing action for Enter key
                if key == "ENTER":
                    if hasattr(self, 'word_app') and self.word_app:
                        try:
                            self.word_app.Selection.TypeParagraph()
                            self.word_app.ActiveDocument.Save()
                            self.last_save_time = time.time()
                            tts_engine.speak("Auto-saving document")
                            print("[INFO] Sent ENTER input and saved document to MS Word.")
                        except Exception as e:
                            print(f"[ERROR] Could not save document: {e}")
                    self.typed_text = ""
                        
        else:
            self.typed_text += key
            if hasattr(self, 'word_app') and self.word_app:
                try:
                    char_to_type = key.lower() if key.isalpha() else key
                    self.word_app.Selection.TypeText(char_to_type)
                except Exception as e:
                    print(f"[WARNING] Word COM error: {e}")
            # Intentionally skipping tts_engine.speak(key) to avoid reading letters
        
        return key
