"""
Chord Detector Module
Detects and identifies chords from musical notes
"""

from music21 import chord as m21_chord, pitch
from typing import List, Dict
import numpy as np


class ChordDetector:
    """Detects chords from detected notes"""
    
    # Chord quality patterns (intervals from root)
    CHORD_PATTERNS = {
        'major': [0, 4, 7],
        'minor': [0, 3, 7],
        'diminished': [0, 3, 6],
        'augmented': [0, 4, 8],
        'major7': [0, 4, 7, 11],
        'minor7': [0, 3, 7, 10],
        'dominant7': [0, 4, 7, 10],
        'diminished7': [0, 3, 6, 9],
        'sus2': [0, 2, 7],
        'sus4': [0, 5, 7],
    }
    
    def __init__(self):
        """Initialize chord detector"""
        self.note_names = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
        
    def detect_chords(self, note_events: List[Dict], time_window: float = 0.5) -> List[Dict]:
        """
        Detect chords from note events
        
        Args:
            note_events: List of note event dictionaries
            time_window: Time window for grouping notes into chords (seconds)
            
        Returns:
            List of detected chord information
        """
        if not note_events:
            return []
            
        # Group notes by time windows
        chord_windows = self._create_time_windows(note_events, time_window)
        
        # Detect chord in each window
        detected_chords = []
        for window_time, notes in chord_windows.items():
            if len(notes) >= 2:  # Need at least 2 notes for a chord
                chord_info = self._identify_chord(notes, window_time)
                if chord_info:
                    detected_chords.append(chord_info)
                    
        return detected_chords
    
    def _create_time_windows(self, note_events: List[Dict], window_size: float) -> Dict[float, List[Dict]]:
        """
        Group notes into time windows
        
        Args:
            note_events: List of note events
            window_size: Size of time window in seconds
            
        Returns:
            Dictionary mapping window start time to notes in that window
        """
        windows = {}
        
        # Sort events by time
        sorted_events = sorted(note_events, key=lambda x: x['time'])
        
        current_window_start = 0.0
        current_window_notes = []
        
        for event in sorted_events:
            event_time = event['time']
            
            # Check if event fits in current window
            if event_time - current_window_start <= window_size:
                current_window_notes.append(event)
            else:
                # Save current window if it has notes
                if current_window_notes:
                    windows[current_window_start] = current_window_notes.copy()
                
                # Start new window
                current_window_start = event_time
                current_window_notes = [event]
                
        # Add last window
        if current_window_notes:
            windows[current_window_start] = current_window_notes
            
        return windows
    
    def _identify_chord(self, notes: List[Dict], time: float) -> Dict:
        """
        Identify chord from a group of notes
        
        Args:
            notes: List of note events occurring together
            time: Time of the chord
            
        Returns:
            Chord information dictionary or None
        """
        # Extract unique note names (without octave)
        note_names = []
        midi_notes = []
        
        for note_event in notes:
            note_name = note_event['note_name']
            # Remove octave number
            base_note = ''.join([c for c in note_name if not c.isdigit()])
            if base_note not in note_names:
                note_names.append(base_note)
                midi_notes.append(note_event['midi_note'])
                
        if len(note_names) < 2:
            return None
            
        # Try to identify using music21
        try:
            # Create pitch objects
            pitches = [pitch.Pitch(midi=m) for m in midi_notes]
            
            # Create chord
            c = m21_chord.Chord(pitches)
            
            # Get chord symbol
            chord_symbol = c.pitchedCommonName
            
            return {
                'time': time,
                'chord': chord_symbol,
                'notes': note_names,
                'root': c.root().name if c.root() else note_names[0]
            }
        except:
            # Fallback to simple pattern matching
            chord_name = self._match_chord_pattern(note_names)
            
            return {
                'time': time,
                'chord': chord_name,
                'notes': note_names,
                'root': note_names[0]
            }
    
    def _match_chord_pattern(self, note_names: List[str]) -> str:
        """
        Match notes to chord pattern
        
        Args:
            note_names: List of note names
            
        Returns:
            Chord name
        """
        if len(note_names) < 2:
            return note_names[0] if note_names else "Unknown"
            
        # Convert note names to pitch classes (0-11)
        pitch_classes = []
        for note_name in note_names:
            if note_name in self.note_names:
                pitch_classes.append(self.note_names.index(note_name))
                
        if not pitch_classes:
            return "Unknown"
            
        # Sort pitch classes
        pitch_classes = sorted(set(pitch_classes))
        
        # Try each note as potential root
        for root_idx, root_pc in enumerate(pitch_classes):
            # Calculate intervals from this root
            intervals = [(pc - root_pc) % 12 for pc in pitch_classes]
            intervals.sort()
            
            # Match against patterns
            for chord_type, pattern in self.CHORD_PATTERNS.items():
                if len(intervals) == len(pattern):
                    if intervals == pattern:
                        root_name = self.note_names[root_pc]
                        return f"{root_name} {chord_type}"
                        
        # No match found, just list the notes
        return " + ".join(note_names)
    
    def analyze_chord_progression(self, chords: List[Dict]) -> Dict:
        """
        Analyze a sequence of chords for common progressions
        
        Args:
            chords: List of chord dictionaries
            
        Returns:
            Analysis results
        """
        if not chords:
            return {'progressions': [], 'key': 'Unknown'}
            
        # Extract chord roots
        roots = [c.get('root', '') for c in chords]
        
        # Common progressions
        common_progressions = {
            'I-IV-V': ['C', 'F', 'G'],
            'I-V-vi-IV': ['C', 'G', 'A', 'F'],
            'ii-V-I': ['D', 'G', 'C'],
            'I-vi-IV-V': ['C', 'A', 'F', 'G'],
        }
        
        found_progressions = []
        for prog_name, prog_pattern in common_progressions.items():
            if self._contains_progression(roots, prog_pattern):
                found_progressions.append(prog_name)
                
        return {
            'progressions': found_progressions,
            'key': self._estimate_key(roots),
            'total_chords': len(chords)
        }
    
    def _contains_progression(self, roots: List[str], pattern: List[str]) -> bool:
        """Check if roots contain a pattern"""
        if len(roots) < len(pattern):
            return False
            
        for i in range(len(roots) - len(pattern) + 1):
            if roots[i:i+len(pattern)] == pattern:
                return True
        return False
    
    def _estimate_key(self, roots: List[str]) -> str:
        """Estimate the key from chord roots"""
        if not roots:
            return "Unknown"
            
        # Simple heuristic: most common root
        from collections import Counter
        root_counts = Counter(roots)
        most_common = root_counts.most_common(1)
        
        if most_common:
            return f"{most_common[0][0]} major"
        return "Unknown"
