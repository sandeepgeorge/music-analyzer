"""
Sheet Music Generator Module
Generates sheet music notation from detected notes
"""

from music21 import stream, note, chord, meter, tempo, clef
from typing import List, Dict
import os


class SheetMusicGenerator:
    """Generates sheet music from detected musical notes"""
    
    def __init__(self):
        """Initialize sheet music generator"""
        self.output_dir = "output"
        os.makedirs(self.output_dir, exist_ok=True)
        
    def generate(self, note_events: List[Dict], output_filename: str = "sheet_music.xml") -> str:
        """
        Generate sheet music from note events
        
        Args:
            note_events: List of note event dictionaries from AudioAnalyzer
            output_filename: Name of output file
            
        Returns:
            Path to generated sheet music file
        """
        # Create a music21 stream
        score = stream.Score()
        part = stream.Part()
        
        # Add metadata
        part.append(clef.TrebleClef())
        part.append(meter.TimeSignature('4/4'))
        part.append(tempo.MetronomeMark(number=120))
        
        if not note_events:
            # Add a rest if no notes detected
            part.append(note.Rest(quarterLength=4.0))
        else:
            # Group notes by time to detect chords
            notes_by_time = self._group_notes_by_time(note_events)
            
            # Convert to music21 notes
            for time_point, notes_at_time in sorted(notes_by_time.items()):
                if len(notes_at_time) == 1:
                    # Single note
                    note_event = notes_at_time[0]
                    n = note.Note(note_event['note_name'])
                    n.quarterLength = self._estimate_duration(note_event, note_events)
                    part.append(n)
                else:
                    # Chord (multiple simultaneous notes)
                    note_names = [n['note_name'] for n in notes_at_time]
                    c = chord.Chord(note_names)
                    c.quarterLength = self._estimate_duration(notes_at_time[0], note_events)
                    part.append(c)
                    
        score.append(part)
        
        # Write to file
        output_path = os.path.join(self.output_dir, output_filename)
        score.write('musicxml', fp=output_path)
        
        # Also save as PNG if possible
        try:
            png_path = output_path.replace('.xml', '.png')
            score.write('lily.png', fp=png_path)
        except:
            # LilyPond not installed, skip PNG generation
            pass
            
        return output_path
    
    def _group_notes_by_time(self, note_events: List[Dict], time_threshold: float = 0.05) -> Dict[float, List[Dict]]:
        """
        Group notes that occur at similar times
        
        Args:
            note_events: List of note events
            time_threshold: Maximum time difference to group notes (seconds)
            
        Returns:
            Dictionary mapping time points to lists of simultaneous notes
        """
        notes_by_time = {}
        
        for event in note_events:
            time = event['time']
            
            # Find if there's already a nearby time point
            found_time = None
            for existing_time in notes_by_time.keys():
                if abs(existing_time - time) <= time_threshold:
                    found_time = existing_time
                    break
                    
            if found_time is not None:
                notes_by_time[found_time].append(event)
            else:
                notes_by_time[time] = [event]
                
        return notes_by_time
    
    def _estimate_duration(self, note_event: Dict, all_events: List[Dict]) -> float:
        """
        Estimate note duration in quarter lengths
        
        Args:
            note_event: The note event to estimate duration for
            all_events: All note events for context
            
        Returns:
            Duration in quarter lengths
        """
        current_time = note_event['time']
        
        # Find next note time
        next_time = None
        for event in all_events:
            if event['time'] > current_time:
                if next_time is None or event['time'] < next_time:
                    next_time = event['time']
                    
        if next_time is None:
            # Last note, use default duration
            return 1.0
            
        # Convert time difference to quarter lengths
        # Assume 120 BPM (0.5 seconds per quarter note)
        duration_seconds = next_time - current_time
        quarter_length = duration_seconds * 2  # At 120 BPM
        
        # Quantize to common note values
        if quarter_length < 0.25:
            return 0.25  # Sixteenth note
        elif quarter_length < 0.5:
            return 0.5  # Eighth note
        elif quarter_length < 1.0:
            return 1.0  # Quarter note
        elif quarter_length < 2.0:
            return 2.0  # Half note
        else:
            return 4.0  # Whole note
    
    def generate_from_midi_notes(self, midi_notes: List[int], durations: List[float]) -> str:
        """
        Generate sheet music from MIDI note numbers and durations
        
        Args:
            midi_notes: List of MIDI note numbers
            durations: List of durations in quarter lengths
            
        Returns:
            Path to generated sheet music file
        """
        score = stream.Score()
        part = stream.Part()
        
        part.append(clef.TrebleClef())
        part.append(meter.TimeSignature('4/4'))
        part.append(tempo.MetronomeMark(number=120))
        
        for midi_note, duration in zip(midi_notes, durations):
            n = note.Note(midi_note)
            n.quarterLength = duration
            part.append(n)
            
        score.append(part)
        
        output_path = os.path.join(self.output_dir, "sheet_music_midi.xml")
        score.write('musicxml', fp=output_path)
        
        return output_path
