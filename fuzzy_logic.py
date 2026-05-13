import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl

class FuzzyDecisionSystem:
    def __init__(self):
        # 1. Define Antecedents (Inputs) and Consequent (Output)
        
        # Blink Duration in milliseconds (0 to 1000)
        self.blink_duration = ctrl.Antecedent(np.arange(0, 1001, 1), 'blink_duration')
        
        # Gaze Stability Time in seconds (0 to 2.0)
        self.gaze_stability = ctrl.Antecedent(np.arange(0, 2.1, 0.1), 'gaze_stability')
        
        # Movement Variance in pixels (0 to 100)
        self.movement_variance = ctrl.Antecedent(np.arange(0, 101, 1), 'movement_variance')
        
        # Selection Confidence (0 to 1)
        self.selection_confidence = ctrl.Consequent(np.arange(0, 1.01, 0.01), 'selection_confidence')

        # 2. Define Membership Functions
        
        # Blink Duration: Short (<150), Medium (150-250), Long (>200)
        self.blink_duration['short'] = fuzz.trapmf(self.blink_duration.universe, [0, 0, 100, 180])
        self.blink_duration['medium'] = fuzz.trimf(self.blink_duration.universe, [120, 180, 260])
        self.blink_duration['long'] = fuzz.trapmf(self.blink_duration.universe, [200, 250, 1000, 1000])

        # Gaze Stability: Low (<0.1), Moderate (0.1-0.3), High (>0.2)
        self.gaze_stability['low'] = fuzz.trapmf(self.gaze_stability.universe, [0, 0, 0.1, 0.2])
        self.gaze_stability['moderate'] = fuzz.trimf(self.gaze_stability.universe, [0.1, 0.2, 0.4])
        self.gaze_stability['high'] = fuzz.trapmf(self.gaze_stability.universe, [0.2, 0.4, 2.0, 2.0])

        # Movement Variance: Small (<50), Medium (40-80), Large (>80)
        self.movement_variance['small'] = fuzz.trapmf(self.movement_variance.universe, [0, 0, 40, 60])
        self.movement_variance['medium'] = fuzz.trimf(self.movement_variance.universe, [50, 70, 90])
        self.movement_variance['large'] = fuzz.trapmf(self.movement_variance.universe, [80, 90, 100, 100])

        # Selection Confidence: Low (<0.4), Medium (0.4-0.7), High (>0.7)
        self.selection_confidence['low'] = fuzz.trapmf(self.selection_confidence.universe, [0, 0, 0.3, 0.5])
        self.selection_confidence['medium'] = fuzz.trimf(self.selection_confidence.universe, [0.3, 0.5, 0.7])
        self.selection_confidence['high'] = fuzz.trapmf(self.selection_confidence.universe, [0.5, 0.8, 1.0, 1.0])

        # 3. Define Rules - Prioritizing intentional blink
        rule1 = ctrl.Rule(self.blink_duration['long'], self.selection_confidence['high'])
        rule2 = ctrl.Rule(self.movement_variance['large'], self.selection_confidence['low'])
        rule3 = ctrl.Rule(self.blink_duration['medium'] & self.gaze_stability['moderate'], self.selection_confidence['medium'])
        
        rule4 = ctrl.Rule(self.blink_duration['short'], self.selection_confidence['low'])
        rule5 = ctrl.Rule(self.gaze_stability['low'], self.selection_confidence['low'])
        
        rule6 = ctrl.Rule(self.blink_duration['long'] & self.gaze_stability['moderate'] & self.movement_variance['small'], self.selection_confidence['high'])
        rule7 = ctrl.Rule(self.blink_duration['medium'] & self.gaze_stability['high'] & self.movement_variance['small'], self.selection_confidence['high'])

        # Build Control System
        self.decision_ctrl = ctrl.ControlSystem([rule1, rule2, rule3, rule4, rule5, rule6, rule7])
        self.decision_sim = ctrl.ControlSystemSimulation(self.decision_ctrl)

    def evaluate(self, blink_duration_ms, stability_sec, variance_px):
        """
        Evaluate inputs and return selection confidence (0 to 1).
        """
        try:
            # Clip inputs to universe bounds to prevent out-of-range errors
            b_dur = np.clip(blink_duration_ms, 0, 1000)
            g_stab = np.clip(stability_sec, 0, 2.0)
            m_var = np.clip(variance_px, 0, 100)

            self.decision_sim.input['blink_duration'] = b_dur
            self.decision_sim.input['gaze_stability'] = g_stab
            self.decision_sim.input['movement_variance'] = m_var

            self.decision_sim.compute()
            return self.decision_sim.output['selection_confidence']
        except Exception as e:
            print(f"[Fuzzy Logic Error] {e}")
            return 0.0

