import pygame
from utils import tts_engine

class MCQExam:
    def __init__(self, width=1280, height=720):
        self.width = width
        self.height = height
        
        # Color Palette - Glassmorphism UI
        self.bg_color = (40, 45, 55, 200) 
        self.border_color = (100, 105, 120, 255)
        self.highlight_color = (100, 200, 100, 255) # Greenish for exam
        self.glow_color = (100, 255, 100, 100)
        self.text_color = (255, 255, 255)
        
        pygame.font.init()
        try:
            self.font = pygame.font.SysFont("segoeui", 32, bold=True)
            self.large_font = pygame.font.SysFont("segoeui", 48, bold=True)
            self.question_font = pygame.font.SysFont("segoeui", 40, bold=True)
        except:
            self.font = pygame.font.Font(None, 40)
            self.large_font = pygame.font.Font(None, 60)
            self.question_font = pygame.font.Font(None, 50)
            
        self.cursor_x = width // 2
        self.cursor_y = height // 2
        
        self.pitch_range = [-15, 10]
        self.yaw_range = [-20, 20]
        
        # Exam State
        self.questions = [
            {
                "q": "What is the powerhouse of the cell?",
                "options": ["Nucleus", "Mitochondria", "Ribosome", "Endoplasmic Reticulum"],
                "answer": 1 # index
            },
            {
                "q": "Which programming language is known as the 'mother of all languages'?",
                "options": ["Java", "Python", "C", "Assembly"],
                "answer": 2
            },
            {
                "q": "What is the capital of France?",
                "options": ["Berlin", "London", "Madrid", "Paris"],
                "answer": 3
            }
        ]
        
        self.current_q_idx = 0
        self.user_answers = [None] * len(self.questions)
        self.exam_finished = False
        self.score = 0
        
        self._calculate_geometry()
        self._speak_current_question()
        
    def _speak_current_question(self):
        if self.exam_finished:
            tts_engine.speak(f"Exam Finished. You scored {self.score} out of {len(self.questions)}")
            return
            
        q = self.questions[self.current_q_idx]
        text = f"Question {self.current_q_idx + 1}: {q['q']} "
        text += f"Option A: {q['options'][0]}, "
        text += f"Option B: {q['options'][1]}, "
        text += f"Option C: {q['options'][2]}, "
        text += f"Option D: {q['options'][3]}"
        tts_engine.speak(text)
        
        
    def _calculate_geometry(self):
        # ESC button (Top Left)
        self.esc_rect = pygame.Rect(30, 30, 120, 80)
        
        # PIP reserved area (Top Right)
        pip_width = int(self.width / 3.5)
        pip_x = self.width - pip_width - 30
        
        # Question Display Box
        self.question_rect = pygame.Rect(170, 30, pip_x - 170 - 20, 120)
        
        # Interactive elements map: "name" -> Rect
        self.interactive_elements = {}
        
        if not self.exam_finished:
            # 4 Options Layout (2x2 grid)
            opt_w = (self.width - 200) // 2
            opt_h = 100
            start_y = 200
            
            self.interactive_elements["OPT_0"] = pygame.Rect(75, start_y, opt_w, opt_h)
            self.interactive_elements["OPT_1"] = pygame.Rect(125 + opt_w, start_y, opt_w, opt_h)
            self.interactive_elements["OPT_2"] = pygame.Rect(75, start_y + opt_h + 30, opt_w, opt_h)
            self.interactive_elements["OPT_3"] = pygame.Rect(125 + opt_w, start_y + opt_h + 30, opt_w, opt_h)
            
            # Action Buttons
            btn_y = start_y + (opt_h * 2) + 80
            btn_w = 200
            center_x = self.width // 2
            
            self.interactive_elements["PREV"] = pygame.Rect(center_x - btn_w - 50, btn_y, btn_w, 80)
            
            if self.current_q_idx < len(self.questions) - 1:
                self.interactive_elements["NEXT"] = pygame.Rect(center_x + 50, btn_y, btn_w, 80)
            else:
                self.interactive_elements["SUBMIT"] = pygame.Rect(center_x + 50, btn_y, btn_w, 80)

    def draw(self, surface, pip_surface=None):
        ui_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        
        # Draw ESC Button
        self._draw_btn(ui_surface, self.esc_rect, "ESC", is_danger=True)

        if self.exam_finished:
            # Result Card
            res_rect = pygame.Rect(self.width//2 - 300, self.height//2 - 150, 600, 300)
            pygame.draw.rect(ui_surface, self.bg_color, res_rect, border_radius=20)
            pygame.draw.rect(ui_surface, self.border_color, res_rect, width=2, border_radius=20)
            
            res_text = self.large_font.render(f"Final Score: {self.score} / {len(self.questions)}", True, (0, 255, 100))
            ui_surface.blit(res_text, res_text.get_rect(center=(self.width//2, self.height//2)))
            
        else:
            # Draw Question block (Glassmorphism card)
            pygame.draw.rect(ui_surface, (30, 35, 40, 230), self.question_rect, border_radius=20)
            pygame.draw.rect(ui_surface, self.border_color, self.question_rect, width=2, border_radius=20)
            
            q_text = f"Q{self.current_q_idx + 1}: {self.questions[self.current_q_idx]['q']}"
            text_surf = self.question_font.render(q_text, True, self.text_color)
            ui_surface.blit(text_surf, (self.question_rect.x + 30, self.question_rect.y + 35))
            
            # Draw Options and Buttons
            for name, rect in self.interactive_elements.items():
                label = ""
                selected = False
                
                if name.startswith("OPT_"):
                    idx = int(name.split("_")[1])
                    prefix = ["A", "B", "C", "D"][idx]
                    label = f"{prefix}) {self.questions[self.current_q_idx]['options'][idx]}"
                    selected = (self.user_answers[self.current_q_idx] == idx)
                else:
                    label = name # NEXT, PREV, SUBMIT
                    
                self._draw_btn(ui_surface, rect, label, is_selected=selected, is_primary=(name in ["NEXT", "SUBMIT"]))
                
        # Draw Webcam PIP in top right
        if pip_surface:
            pip_rect = pip_surface.get_rect(topright=(self.width - 30, 30))
            pygame.draw.rect(ui_surface, self.highlight_color, pip_rect.inflate(6, 6), width=3, border_radius=10)
            ui_surface.blit(pip_surface, pip_rect)

        # Draw Cursor Crosshair
        pygame.draw.circle(ui_surface, (0, 255, 100, 200), (int(self.cursor_x), int(self.cursor_y)), 15)
        pygame.draw.circle(ui_surface, (255, 255, 255, 255), (int(self.cursor_x), int(self.cursor_y)), 15, 2)
        
        surface.blit(ui_surface, (0, 0))
        
    def _draw_btn(self, surface, rect, text, is_danger=False, is_selected=False, is_primary=False):
        is_hovered = rect.collidepoint(self.cursor_x, self.cursor_y)
        
        if is_hovered or is_selected:
            if is_danger:
                glow = (255, 50, 50, 100)
                fill = (255, 50, 50, 255)
            elif is_primary:
                glow = (100, 200, 255, 100)
                fill = (50, 150, 255, 255)
            else:
                glow = self.glow_color
                fill = self.highlight_color
                
            pygame.draw.rect(surface, glow, rect.inflate(10, 10), border_radius=15)
            pygame.draw.rect(surface, fill, rect, border_radius=10)
            t_color = (255, 255, 255)
        else:
            pygame.draw.rect(surface, self.bg_color, rect, border_radius=10)
            pygame.draw.rect(surface, self.border_color, rect, width=2, border_radius=10)
            t_color = self.text_color
            
        font_to_use = self.font if len(text) < 15 else pygame.font.SysFont("segoeui", 24, bold=True)
        text_surf = font_to_use.render(text, True, t_color)
        
        # Fit text into button
        t_rect = text_surf.get_rect(center=rect.center)
        if t_rect.width > rect.width - 20:
             text_surf = text_surf.subsurface((0, 0, rect.width - 20, t_rect.height))
             t_rect = text_surf.get_rect(center=rect.center)
             
        surface.blit(text_surf, t_rect)

    def update_cursor(self, pitch, yaw):
        yaw_clipped = max(min(yaw, self.yaw_range[1]), self.yaw_range[0])
        yaw_norm = (yaw_clipped - self.yaw_range[0]) / (self.yaw_range[1] - self.yaw_range[0])
        target_x = yaw_norm * self.width
        
        pitch_clipped = max(min(pitch, self.pitch_range[1]), self.pitch_range[0])
        pitch_norm = (pitch_clipped - self.pitch_range[0]) / (self.pitch_range[1] - self.pitch_range[0])
        target_y = pitch_norm * self.height 

        alpha = 0.2
        self.cursor_x = self.cursor_x + alpha * (target_x - self.cursor_x)
        self.cursor_y = self.cursor_y + alpha * (target_y - self.cursor_y)
        
        self.cursor_x = max(0, min(self.width, self.cursor_x))
        self.cursor_y = max(0, min(self.height, self.cursor_y))

    def select_current_key(self):
        if self.esc_rect.collidepoint(self.cursor_x, self.cursor_y):
            return "ESC"

        if self.exam_finished:
            return None
            
        for name, rect in self.interactive_elements.items():
            if rect.collidepoint(self.cursor_x, self.cursor_y):
                if name.startswith("OPT_"):
                    idx = int(name.split("_")[1])
                    self.user_answers[self.current_q_idx] = idx
                    tts_engine.speak(f"Option {['A', 'B', 'C', 'D'][idx]} selected.")
                elif name == "NEXT":
                    self.current_q_idx += 1
                    self._calculate_geometry()
                    self._speak_current_question()
                elif name == "PREV":
                    if self.current_q_idx > 0:
                        self.current_q_idx -= 1
                        self._calculate_geometry()
                        self._speak_current_question()
                elif name == "SUBMIT":
                    self._calculate_score()
                    self.exam_finished = True
                    self._speak_current_question()
                    
                return name
                
        return None
        
    def _calculate_score(self):
        self.score = 0
        for i, q in enumerate(self.questions):
            if self.user_answers[i] == q["answer"]:
                self.score += 1
