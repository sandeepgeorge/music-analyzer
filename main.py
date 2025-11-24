"""
Music Analyzer - Main Application
Analyzes audio files and visualizes piano keys being pressed in real-time
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
from pathlib import Path
from typing import Optional, List, Dict

from audio_analyzer import AudioAnalyzer
from piano_visualizer import PianoVisualizer
from sheet_music_generator import SheetMusicGenerator
from chord_detector import ChordDetector


class MusicAnalyzerApp:
    """Main application for music analysis and visualization"""
    
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Music Analyzer - Piano Visualizer")
        self.root.geometry("1200x700")
        
        # Initialize components
        self.audio_analyzer: Optional[AudioAnalyzer] = None
        self.piano_visualizer: Optional[PianoVisualizer] = None
        self.sheet_music_generator = SheetMusicGenerator()
        self.chord_detector = ChordDetector()
        
        # State variables
        self.audio_file_path: Optional[str] = None
        self.is_playing = False
        self.current_time = 0.0
        self.detected_chords: List[Dict] = []
        self.current_chord_info: Optional[Dict] = None
        
        self._setup_ui()
        
    def _setup_ui(self):
        """Setup the user interface"""
        # Top control panel
        control_frame = ttk.Frame(self.root, padding="10")
        control_frame.pack(side=tk.TOP, fill=tk.X)
        
        # File selection
        ttk.Button(
            control_frame, 
            text="Load Audio File", 
            command=self._load_audio_file
        ).pack(side=tk.LEFT, padx=5)
        
        self.file_label = ttk.Label(control_frame, text="No file loaded")
        self.file_label.pack(side=tk.LEFT, padx=10)
        
        # Playback controls
        ttk.Separator(control_frame, orient=tk.VERTICAL).pack(
            side=tk.LEFT, fill=tk.Y, padx=10
        )
        
        self.play_button = ttk.Button(
            control_frame, 
            text="Play", 
            command=self._toggle_playback,
            state=tk.DISABLED
        )
        self.play_button.pack(side=tk.LEFT, padx=5)
        
        # Music generation controls
        ttk.Separator(control_frame, orient=tk.VERTICAL).pack(
            side=tk.LEFT, fill=tk.Y, padx=10
        )
        
        ttk.Button(
            control_frame, 
            text="Generate Sheet Music", 
            command=self._generate_sheet_music,
            state=tk.DISABLED
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            control_frame, 
            text="Show Chords", 
            command=self._show_chords,
            state=tk.DISABLED
        ).pack(side=tk.LEFT, padx=5)
        
        # Progress bar
        progress_frame = ttk.Frame(self.root, padding="10")
        progress_frame.pack(side=tk.TOP, fill=tk.X)
        
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Scale(
            progress_frame,
            from_=0,
            to=100,
            orient=tk.HORIZONTAL,
            variable=self.progress_var,
            command=self._on_progress_change
        )
        self.progress_bar.pack(fill=tk.X, padx=5)
        
        self.time_label = ttk.Label(progress_frame, text="0:00 / 0:00")
        self.time_label.pack(pady=5)
        
        # Chord display (above piano)
        chord_frame = ttk.Frame(self.root)
        chord_frame.pack(side=tk.TOP, fill=tk.X, padx=10, pady=(10, 0))
        
        ttk.Label(chord_frame, text="Current Chord:", font=("Arial", 10, "bold")).pack(side=tk.LEFT, padx=5)
        self.chord_label = ttk.Label(chord_frame, text="--", font=("Arial", 16, "bold"), foreground="#1976D2")
        self.chord_label.pack(side=tk.LEFT, padx=10)
        
        ttk.Label(chord_frame, text="Notes:", font=("Arial", 10)).pack(side=tk.LEFT, padx=(20, 5))
        self.chord_notes_label = ttk.Label(chord_frame, text="--", font=("Arial", 12))
        self.chord_notes_label.pack(side=tk.LEFT, padx=5)
        
        # Piano visualization canvas
        canvas_frame = ttk.Frame(self.root)
        canvas_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.canvas = tk.Canvas(canvas_frame, bg="white", height=300)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # Info panel
        info_frame = ttk.LabelFrame(self.root, text="Analysis Info", padding="10")
        info_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=10, pady=10)
        
        self.info_text = tk.Text(info_frame, height=6, wrap=tk.WORD)
        self.info_text.pack(fill=tk.BOTH, expand=True)
        
    def _load_audio_file(self):
        """Load an audio file for analysis"""
        file_path = filedialog.askopenfilename(
            title="Select Audio File",
            filetypes=[
                ("Audio Files", "*.mp3 *.wav *.flac *.ogg"),
                ("All Files", "*.*")
            ]
        )
        
        if not file_path:
            return
            
        self.audio_file_path = file_path
        self.file_label.config(text=Path(file_path).name)
        
        # Analyze audio in background thread
        self._update_info("Loading and analyzing audio file...")
        threading.Thread(target=self._analyze_audio, daemon=True).start()
        
    def _analyze_audio(self):
        """Analyze the loaded audio file"""
        try:
            self.audio_analyzer = AudioAnalyzer(self.audio_file_path)
            self.piano_visualizer = PianoVisualizer(
                self.canvas, 
                self.audio_analyzer
            )
            
            # Detect chords in background
            notes = self.audio_analyzer.get_detected_notes()
            self.detected_chords = self.chord_detector.detect_chords(notes)
            
            # Enable controls
            self.root.after(0, self._enable_controls)
            
            # Update info
            duration = self.audio_analyzer.get_duration()
            tempo = self.audio_analyzer.get_tempo()
            info = f"Duration: {self._format_time(duration)}\n"
            info += f"Estimated Tempo: {tempo:.1f} BPM\n"
            info += f"Sample Rate: {self.audio_analyzer.sample_rate} Hz\n"
            info += f"Detected {len(self.audio_analyzer.note_events)} notes\n"
            info += f"Detected {len(self.detected_chords)} chords\n"
            
            # Show note distribution
            if len(self.audio_analyzer.note_events) > 0:
                note_names = [n['note_name'] for n in self.audio_analyzer.note_events]
                from collections import Counter
                top_notes = Counter(note_names).most_common(5)
                info += f"Top notes: {', '.join([f'{n}({c})' for n, c in top_notes])}\n"
            
            info += "Analysis complete. Press Play to start visualization."
            
            self.root.after(0, lambda: self._update_info(info))
            
        except Exception as e:
            self.root.after(
                0, 
                lambda: messagebox.showerror("Error", f"Failed to analyze audio: {str(e)}")
            )
            
    def _enable_controls(self):
        """Enable playback and generation controls"""
        self.play_button.config(state=tk.NORMAL)
        for widget in self.root.winfo_children():
            if isinstance(widget, ttk.Frame):
                for child in widget.winfo_children():
                    if isinstance(child, ttk.Button) and child != self.play_button:
                        child.config(state=tk.NORMAL)
                        
    def _toggle_playback(self):
        """Toggle play/pause"""
        if not self.audio_analyzer:
            return
            
        if self.is_playing:
            self._pause()
        else:
            self._play()
            
    def _play(self):
        """Start playback"""
        self.is_playing = True
        self.play_button.config(text="Pause")
        self.audio_analyzer.play(self.current_time)
        self._update_visualization()
        
    def _pause(self):
        """Pause playback"""
        self.is_playing = False
        self.play_button.config(text="Play")
        self.audio_analyzer.pause()
        
    def _update_visualization(self):
        """Update piano visualization during playback"""
        if not self.is_playing or not self.audio_analyzer:
            return
            
        self.current_time = self.audio_analyzer.get_current_time()
        
        # Update progress bar
        duration = self.audio_analyzer.get_duration()
        if duration > 0:
            progress = (self.current_time / duration) * 100
            self.progress_var.set(progress)
            
        # Update time label
        self.time_label.config(
            text=f"{self._format_time(self.current_time)} / {self._format_time(duration)}"
        )
        
        # Update current chord display
        self._update_chord_display(self.current_time)
        
        # Update piano visualization
        if self.piano_visualizer:
            self.piano_visualizer.update(self.current_time)
            
            # Show active note count in title
            active_keys = self.audio_analyzer.get_active_keys_at_time(self.current_time)
            if len(active_keys) > 0:
                self.root.title(f"Music Analyzer - {len(active_keys)} keys active")
            else:
                self.root.title("Music Analyzer - Piano Visualizer")
            
        # Check if playback finished
        if self.current_time >= duration:
            self._pause()
            self.current_time = 0
            return
            
        # Schedule next update (aim for ~60 FPS)
        self.root.after(16, self._update_visualization)
        
    def _on_progress_change(self, value):
        """Handle progress bar change"""
        if not self.audio_analyzer:
            return
            
        duration = self.audio_analyzer.get_duration()
        self.current_time = (float(value) / 100) * duration
        
        # Update chord display when seeking
        self._update_chord_display(self.current_time)
        
        if self.is_playing:
            self.audio_analyzer.seek(self.current_time)
            
    def _generate_sheet_music(self):
        """Generate and display sheet music"""
        if not self.audio_analyzer:
            return
            
        try:
            self._update_info("Generating sheet music...")
            notes = self.audio_analyzer.get_detected_notes()
            output_path = self.sheet_music_generator.generate(notes)
            
            messagebox.showinfo(
                "Sheet Music Generated", 
                f"Sheet music saved to:\n{output_path}"
            )
            self._update_info(f"Sheet music saved to: {output_path}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate sheet music: {str(e)}")
            
    def _show_chords(self):
        """Detect and display chord progression"""
        if not self.audio_analyzer:
            return
            
        try:
            chord_text = "Detected Chord Progression:\n\n"
            for chord_info in self.detected_chords:
                chord_text += f"{chord_info['time']:.2f}s: {chord_info['chord']}\n"
                
            if not self.detected_chords:
                chord_text += "No chords detected. Try a file with more harmonic content."
                
            self._update_info(chord_text)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to display chords: {str(e)}")
    
    def _update_chord_display(self, current_time: float):
        """
        Update the chord display labels based on current time
        
        Args:
            current_time: Current playback time in seconds
        """
        if not self.detected_chords:
            self.chord_label.config(text="--")
            self.chord_notes_label.config(text="--")
            return
        
        # Find the chord at the current time (with some look-ahead)
        current_chord = None
        for chord_info in self.detected_chords:
            chord_time = chord_info['time']
            # Show chord if we're within 0.5 seconds after it starts
            if chord_time <= current_time < chord_time + 0.5:
                current_chord = chord_info
                break
            # Also check if this is the active chord (closest before current time)
            elif chord_time <= current_time:
                if current_chord is None or chord_time > current_chord['time']:
                    current_chord = chord_info
        
        if current_chord and current_chord != self.current_chord_info:
            self.current_chord_info = current_chord
            self.chord_label.config(text=current_chord['chord'])
            notes_text = " - ".join(current_chord.get('notes', []))
            self.chord_notes_label.config(text=notes_text)
        elif current_chord is None:
            self.chord_label.config(text="--")
            self.chord_notes_label.config(text="--")
            self.current_chord_info = None
            
    def _update_info(self, text: str):
        """Update info text panel"""
        self.info_text.delete(1.0, tk.END)
        self.info_text.insert(1.0, text)
        
    @staticmethod
    def _format_time(seconds: float) -> str:
        """Format time in MM:SS format"""
        minutes = int(seconds // 60)
        seconds = int(seconds % 60)
        return f"{minutes}:{seconds:02d}"
        
    def run(self):
        """Start the application"""
        self.root.mainloop()


def main():
    """Entry point"""
    root = tk.Tk()
    app = MusicAnalyzerApp(root)
    app.run()


if __name__ == "__main__":
    main()
