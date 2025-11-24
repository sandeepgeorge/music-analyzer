"""
Piano Visualizer Module
Renders a virtual piano keyboard and highlights pressed keys
"""

import tkinter as tk
import numpy as np
from typing import List, Optional
from audio_analyzer import AudioAnalyzer


class PianoVisualizer:
    """Visualizes a piano keyboard with real-time key presses"""
    
    # Piano key dimensions
    WHITE_KEY_WIDTH = 30
    WHITE_KEY_HEIGHT = 150
    BLACK_KEY_WIDTH = 18
    BLACK_KEY_HEIGHT = 90
    
    # Colors
    WHITE_KEY_COLOR = "#FFFFFF"
    BLACK_KEY_COLOR = "#000000"
    WHITE_KEY_PRESSED = "#4CAF50"
    BLACK_KEY_PRESSED = "#81C784"
    KEY_BORDER = "#333333"
    
    # Piano layout pattern (7 white keys + 5 black keys per octave)
    # True = black key position exists after this white key
    OCTAVE_PATTERN = [True, True, False, True, True, True, False]  # C C# D D# E F F# G G# A A# B
    
    def __init__(self, canvas: tk.Canvas, audio_analyzer: AudioAnalyzer):
        """
        Initialize piano visualizer
        
        Args:
            canvas: Tkinter canvas to draw on
            audio_analyzer: AudioAnalyzer instance for note detection
        """
        self.canvas = canvas
        self.audio_analyzer = audio_analyzer
        
        # Piano has 88 keys: A0 to C8
        # 52 white keys, 36 black keys
        self.num_keys = 88
        self.start_note = 21  # MIDI note A0
        
        # Build key layout
        self._build_key_layout()
        
        # Draw initial piano
        self._draw_piano()
        
        # Track currently pressed keys
        self.pressed_keys: List[int] = []
        
        # Beat visualization
        self.beat_indicator = None
        self.beat_times = audio_analyzer.get_beat_times()
        
    def _build_key_layout(self):
        """Build the layout of piano keys"""
        self.white_keys = []
        self.black_keys = []
        
        # Start with A0, which begins at the 10th key of an octave (A)
        # Full piano: A0 (white) to C8 (white)
        # Pattern starts at A (index 5 in C major scale)
        
        white_key_index = 0
        
        for key_num in range(self.num_keys):
            midi_note = self.start_note + key_num
            octave = (midi_note - 12) // 12  # Adjusted for C-based octaves
            note_in_octave = midi_note % 12
            
            # Notes: C=0, C#=1, D=2, D#=3, E=4, F=5, F#=6, G=7, G#=8, A=9, A#=10, B=11
            is_black = note_in_octave in [1, 3, 6, 8, 10]  # C#, D#, F#, G#, A#
            
            if is_black:
                self.black_keys.append({
                    'key_num': key_num + 1,  # 1-indexed for user display
                    'midi_note': midi_note,
                    'white_key_index': white_key_index - 1,  # Position relative to previous white key
                    'canvas_id': None
                })
            else:
                self.white_keys.append({
                    'key_num': key_num + 1,
                    'midi_note': midi_note,
                    'index': white_key_index,
                    'canvas_id': None
                })
                white_key_index += 1
                
    def _draw_piano(self):
        """Draw the piano keyboard on canvas"""
        self.canvas.delete("all")
        
        # Calculate canvas dimensions
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()
        
        if canvas_width <= 1:
            canvas_width = 1200
        if canvas_height <= 1:
            canvas_height = 300
            
        # Calculate scaling to fit canvas
        total_white_keys = len(self.white_keys)
        available_width = canvas_width - 40  # Margins
        key_width = min(self.WHITE_KEY_WIDTH, available_width / total_white_keys)
        
        scale_factor = key_width / self.WHITE_KEY_WIDTH
        white_key_height = self.WHITE_KEY_HEIGHT * scale_factor
        black_key_width = self.BLACK_KEY_WIDTH * scale_factor
        black_key_height = self.BLACK_KEY_HEIGHT * scale_factor
        
        # Center piano on canvas
        start_x = (canvas_width - (total_white_keys * key_width)) / 2
        start_y = (canvas_height - white_key_height) / 2
        
        # Draw white keys first
        for i, white_key in enumerate(self.white_keys):
            x = start_x + (i * key_width)
            y = start_y
            
            canvas_id = self.canvas.create_rectangle(
                x, y,
                x + key_width, y + white_key_height,
                fill=self.WHITE_KEY_COLOR,
                outline=self.KEY_BORDER,
                width=1,
                tags="white_key"
            )
            white_key['canvas_id'] = canvas_id
            white_key['coords'] = (x, y, key_width, white_key_height)
            
        # Draw black keys on top
        for black_key in self.black_keys:
            white_idx = black_key['white_key_index']
            if 0 <= white_idx < len(self.white_keys):
                white_x, white_y, white_w, _ = self.white_keys[white_idx]['coords']
                
                # Position black key between white keys
                x = white_x + white_w - (black_key_width / 2)
                y = start_y
                
                canvas_id = self.canvas.create_rectangle(
                    x, y,
                    x + black_key_width, y + black_key_height,
                    fill=self.BLACK_KEY_COLOR,
                    outline=self.KEY_BORDER,
                    width=1,
                    tags="black_key"
                )
                black_key['canvas_id'] = canvas_id
                black_key['coords'] = (x, y, black_key_width, black_key_height)
                
        # Draw beat indicator
        indicator_y = start_y - 30
        self.beat_indicator = self.canvas.create_oval(
            canvas_width / 2 - 15, indicator_y,
            canvas_width / 2 + 15, indicator_y + 30,
            fill="gray",
            outline="black",
            tags="beat_indicator"
        )
        
    def update(self, current_time: float):
        """
        Update visualization based on current time
        
        Args:
            current_time: Current playback time in seconds
        """
        # Get active keys at current time
        active_keys = self.audio_analyzer.get_active_keys_at_time(current_time)
        
        # Update key colors
        self._update_key_colors(active_keys)
        
        # Update beat indicator
        self._update_beat_indicator(current_time)
        
        # Store pressed keys
        self.pressed_keys = active_keys
        
    def _update_key_colors(self, active_keys: List[int]):
        """
        Update colors of keys based on which are active
        
        Args:
            active_keys: List of active piano key numbers (1-88)
        """
        # Update white keys
        for white_key in self.white_keys:
            key_num = white_key['key_num']
            canvas_id = white_key['canvas_id']
            
            if canvas_id:
                if key_num in active_keys:
                    self.canvas.itemconfig(canvas_id, fill=self.WHITE_KEY_PRESSED)
                else:
                    self.canvas.itemconfig(canvas_id, fill=self.WHITE_KEY_COLOR)
                    
        # Update black keys
        for black_key in self.black_keys:
            key_num = black_key['key_num']
            canvas_id = black_key['canvas_id']
            
            if canvas_id:
                if key_num in active_keys:
                    self.canvas.itemconfig(canvas_id, fill=self.BLACK_KEY_PRESSED)
                else:
                    self.canvas.itemconfig(canvas_id, fill=self.BLACK_KEY_COLOR)
                    
    def _update_beat_indicator(self, current_time: float):
        """
        Update beat indicator to pulse on beats
        
        Args:
            current_time: Current time in seconds
        """
        if self.beat_indicator is None:
            return
            
        # Check if current time is near a beat
        is_on_beat = False
        for beat_time in self.beat_times:
            if abs(current_time - beat_time) < 0.1:  # 100ms window
                is_on_beat = True
                break
                
        # Update indicator color
        if is_on_beat:
            self.canvas.itemconfig(self.beat_indicator, fill="#FF5722")
        else:
            self.canvas.itemconfig(self.beat_indicator, fill="#CCCCCC")
            
    def resize(self):
        """Redraw piano when canvas is resized"""
        self._draw_piano()
