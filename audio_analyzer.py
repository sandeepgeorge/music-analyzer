"""
Audio Analyzer Module
Handles audio file loading, pitch detection, and tempo analysis
"""

import librosa
import numpy as np
import pygame
from typing import List, Dict, Tuple, Optional


class AudioAnalyzer:
    """Analyzes audio files for pitch, tempo, and musical notes"""
    
    def __init__(self, file_path: str):
        """
        Initialize audio analyzer with an audio file
        
        Args:
            file_path: Path to the audio file
        """
        self.file_path = file_path
        
        # Load audio file
        self.y, self.sample_rate = librosa.load(file_path, sr=None)
        self.duration = librosa.get_duration(y=self.y, sr=self.sample_rate)
        
        # Analyze tempo
        self.tempo, self.beat_frames = librosa.beat.beat_track(
            y=self.y, 
            sr=self.sample_rate
        )
        self.beat_times = librosa.frames_to_time(
            self.beat_frames, 
            sr=self.sample_rate
        )
        
        # Detect pitches and notes
        self._analyze_pitches()
        
        # Initialize pygame for audio playback
        pygame.mixer.init(frequency=self.sample_rate)
        pygame.mixer.music.load(file_path)
        
        self.is_playing = False
        self.start_time = 0.0
        
    def _analyze_pitches(self):
        """Analyze pitches optimized for piano sound clarity"""
        print("Analyzing pitches with piano-optimized algorithm...")
        
        # Use CQT-based chroma for better piano harmonic detection
        self.chroma = librosa.feature.chroma_cqt(
            y=self.y, 
            sr=self.sample_rate,
            hop_length=256,  # Smaller hop for better time resolution
            n_chroma=12,
            bins_per_octave=36  # Higher resolution for piano tuning
        )
        
        # Piano-optimized onset detection with higher sensitivity
        onset_frames = librosa.onset.onset_detect(
            y=self.y, 
            sr=self.sample_rate,
            hop_length=256,
            backtrack=True,  # More accurate onset timing
            pre_max=3,
            post_max=3,
            pre_avg=3,
            post_avg=3,
            delta=0.05,  # Lower threshold for softer notes
            wait=10  # Minimum frames between onsets
        )
        self.onset_times = librosa.frames_to_time(
            onset_frames, 
            sr=self.sample_rate,
            hop_length=256
        )
        
        # Use piptrack with piano-specific parameters
        self.pitches, self.magnitudes = librosa.piptrack(
            y=self.y,
            sr=self.sample_rate,
            hop_length=256,  # Better time resolution
            fmin=librosa.note_to_hz('A0'),  # Full piano range
            fmax=librosa.note_to_hz('C8'),
            n_fft=4096,  # Larger FFT for better frequency resolution on piano
            threshold=0.2  # Higher threshold for cleaner detection
        )
        
        # Time array for pitch frames
        self.pitch_times = librosa.frames_to_time(
            np.arange(self.pitches.shape[1]),
            sr=self.sample_rate,
            hop_length=256
        )
        
        # Extract note events with piano-optimized filtering
        self._extract_note_events()
        
    def _extract_note_events(self):
        """Extract note events with harmonic filtering to prevent wrong notes"""
        self.note_events: List[Dict] = []
        
        # Stricter parameters to reduce false positives
        magnitude_threshold = 0.4  # Higher threshold to ignore weak harmonics
        min_note_duration = 0.1  # 100ms minimum for real piano notes
        harmonic_ratio_threshold = 0.5  # Reject if likely a harmonic
        
        # Track active notes with duration
        active_notes = {}  # {piano_key: {'start': time, 'midi': note, 'mag': magnitude}}
        prev_keys = set()
        
        for i, time in enumerate(self.pitch_times):
            current_keys = set()
            frame_candidates = []
            
            # Get top 8 pitches to check for harmonics
            frame_mags = self.magnitudes[:, i]
            top_indices = np.argsort(frame_mags)[-8:]
            
            # Collect candidate notes
            for idx in top_indices:
                pitch = self.pitches[idx, i]
                magnitude = frame_mags[idx]
                
                if pitch > 0 and magnitude > magnitude_threshold:
                    midi_note = librosa.hz_to_midi(pitch)
                    midi_note = int(round(midi_note))
                    piano_key = self._midi_to_piano_key(midi_note)
                    
                    if piano_key is not None:
                        frame_candidates.append({
                            'pitch': pitch,
                            'midi': midi_note,
                            'key': piano_key,
                            'mag': magnitude
                        })
            
            # Filter out harmonics - keep only fundamental frequencies
            frame_candidates.sort(key=lambda x: x['mag'], reverse=True)
            filtered_candidates = []
            
            for candidate in frame_candidates:
                is_fundamental = True
                
                # Check if this is a harmonic of a stronger note
                for other in filtered_candidates:
                    freq_ratio = candidate['pitch'] / other['pitch']
                    
                    # Check if this is 2x, 3x, 4x etc. of another frequency
                    if abs(freq_ratio - round(freq_ratio)) < 0.05 and freq_ratio > 1.5:
                        # Likely a harmonic, not fundamental
                        if candidate['mag'] < other['mag'] * 1.5:  # Harmonic should be weaker
                            is_fundamental = False
                            break
                    
                    # Also check if another note is a harmonic of this one
                    inv_ratio = other['pitch'] / candidate['pitch']
                    if abs(inv_ratio - round(inv_ratio)) < 0.05 and inv_ratio > 1.5:
                        if other['mag'] < candidate['mag'] * harmonic_ratio_threshold:
                            # Other note is likely our harmonic, keep this one
                            pass
                
                # Cross-validate with chromagram for pitch class
                if is_fundamental and i < self.chroma.shape[1]:
                    chroma_frame = self.chroma[:, i]
                    note_chroma = candidate['midi'] % 12
                    
                    # Check if this pitch class is strong in chromagram
                    if chroma_frame[note_chroma] < 0.3:  # Weak chroma support
                        is_fundamental = False
                
                if is_fundamental:
                    filtered_candidates.append(candidate)
                    
                    # Limit to 5 simultaneous notes (realistic for piano)
                    if len(filtered_candidates) >= 5:
                        break
            
            # Add validated notes to current keys
            for candidate in filtered_candidates:
                piano_key = candidate['key']
                current_keys.add(piano_key)
                
                if piano_key not in active_notes:
                    active_notes[piano_key] = {
                        'start': time,
                        'midi': candidate['midi'],
                        'mag': candidate['mag'],
                        'max_mag': candidate['mag']
                    }
                else:
                    active_notes[piano_key]['max_mag'] = max(
                        active_notes[piano_key]['max_mag'],
                        candidate['mag']
                    )
            
            # Detect note endings
            ended_keys = prev_keys - current_keys
            for piano_key in ended_keys:
                if piano_key in active_notes:
                    note_info = active_notes[piano_key]
                    duration = time - note_info['start']
                    
                    # Only keep notes meeting minimum duration
                    if duration >= min_note_duration:
                        note_name = librosa.midi_to_note(note_info['midi'])
                        self.note_events.append({
                            'time': note_info['start'],
                            'end_time': time,
                            'duration': duration,
                            'frequency': librosa.midi_to_hz(note_info['midi']),
                            'midi_note': note_info['midi'],
                            'note_name': note_name,
                            'piano_key': piano_key,
                            'magnitude': note_info['max_mag']
                        })
                    
                    del active_notes[piano_key]
            
            prev_keys = current_keys.copy()
        
        # Finalize remaining notes
        final_time = self.pitch_times[-1]
        for piano_key, note_info in active_notes.items():
            duration = final_time - note_info['start']
            if duration >= min_note_duration:
                note_name = librosa.midi_to_note(note_info['midi'])
                self.note_events.append({
                    'time': note_info['start'],
                    'end_time': final_time,
                    'duration': duration,
                    'frequency': librosa.midi_to_hz(note_info['midi']),
                    'midi_note': note_info['midi'],
                    'note_name': note_name,
                    'piano_key': piano_key,
                    'magnitude': note_info['max_mag']
                })
        
        # Sort by time
        self.note_events.sort(key=lambda x: x['time'])
        
        # Post-process: Remove isolated spurious notes
        self._remove_spurious_notes()
        
        print(f"Detected {len(self.note_events)} validated piano notes (after harmonic filtering)")
        if self.note_events:
            print(f"First note: {self.note_events[0]['note_name']} at {self.note_events[0]['time']:.2f}s (duration: {self.note_events[0]['duration']:.3f}s)")
            print(f"Sample notes: {[e['note_name'] for e in self.note_events[:10]]}")
            
            # Piano-specific statistics
            avg_duration = np.mean([e['duration'] for e in self.note_events])
            print(f"Average note duration: {avg_duration:.3f}s (piano typical: 0.2-2.0s)")
            
            # Note distribution
            note_names = [e['note_name'] for e in self.note_events]
            unique_notes = set([n[:-1] for n in note_names])  # Remove octave numbers
            print(f"Unique notes detected: {len(unique_notes)} different pitches")
        else:
            print("WARNING: No piano notes detected!")
    
    def _remove_spurious_notes(self):
        """Remove isolated notes that are likely detection errors"""
        if len(self.note_events) < 3:
            return
        
        filtered_events = []
        
        for i, event in enumerate(self.note_events):
            # Check if note has nearby neighbors (within 2 seconds)
            has_neighbor = False
            time_window = 2.0
            
            for j, other in enumerate(self.note_events):
                if i != j and abs(event['time'] - other['time']) < time_window:
                    has_neighbor = True
                    break
            
            # Keep notes with neighbors OR very long duration (likely real)
            if has_neighbor or event['duration'] > 0.3:
                filtered_events.append(event)
        
        self.note_events = filtered_events
    
    @staticmethod
    def _midi_to_piano_key(midi_note: int) -> Optional[int]:
        """
        Convert MIDI note to piano key number (1-88)
        A0 (MIDI 21) = key 1, C8 (MIDI 108) = key 88
        
        Args:
            midi_note: MIDI note number
            
        Returns:
            Piano key number (1-88) or None if out of range
        """
        # Piano range: A0 (MIDI 21) to C8 (MIDI 108)
        if 21 <= midi_note <= 108:
            return midi_note - 20
        return None
    
    def get_active_keys_at_time(self, time: float, window: float = 0.1) -> List[int]:
        """
        Get piano keys active at given time (optimized for piano note durations)
        
        Args:
            time: Time in seconds
            window: Not used - relies on note durations instead
            
        Returns:
            List of active piano key numbers
        """
        active_keys = []
        
        # Debug: Check total notes
        if not hasattr(self, '_debug_printed'):
            print(f"Total note events available: {len(self.note_events)}")
            if len(self.note_events) > 0:
                print(f"Time range: {self.note_events[0]['time']:.2f}s to {self.note_events[-1]['time']:.2f}s")
            self._debug_printed = True
        
        for event in self.note_events:
            # Use precise note duration for piano clarity
            if 'end_time' in event:
                # Check if time falls within note duration
                if event['time'] <= time <= event['end_time']:
                    if event['piano_key'] not in active_keys:
                        active_keys.append(event['piano_key'])
            else:
                # Fallback to window (shouldn't happen with new algorithm)
                if abs(event['time'] - time) <= window:
                    if event['piano_key'] not in active_keys:
                        active_keys.append(event['piano_key'])
                    
        return active_keys
    
    def get_tempo(self) -> float:
        """Get estimated tempo in BPM"""
        return float(self.tempo)
    
    def get_duration(self) -> float:
        """Get audio duration in seconds"""
        return self.duration
    
    def get_beat_times(self) -> np.ndarray:
        """Get detected beat times"""
        return self.beat_times
    
    def get_detected_notes(self) -> List[Dict]:
        """Get all detected note events"""
        return self.note_events
    
    def play(self, start_time: float = 0.0):
        """
        Start audio playback
        
        Args:
            start_time: Time to start playback (seconds)
        """
        pygame.mixer.music.play(start=start_time)
        self.is_playing = True
        self.start_time = start_time
        
    def pause(self):
        """Pause audio playback"""
        pygame.mixer.music.pause()
        self.is_playing = False
        
    def stop(self):
        """Stop audio playback"""
        pygame.mixer.music.stop()
        self.is_playing = False
        
    def seek(self, time: float):
        """
        Seek to a specific time in the audio
        
        Args:
            time: Time in seconds
        """
        if self.is_playing:
            pygame.mixer.music.stop()
            pygame.mixer.music.play(start=time)
        self.start_time = time
        
    def get_current_time(self) -> float:
        """
        Get current playback time
        
        Returns:
            Current time in seconds
        """
        if self.is_playing:
            return self.start_time + (pygame.mixer.music.get_pos() / 1000.0)
        return self.start_time
    
    def get_chroma_at_time(self, time: float) -> np.ndarray:
        """
        Get chromagram features at a specific time
        
        Args:
            time: Time in seconds
            
        Returns:
            12-element chroma vector
        """
        frame = librosa.time_to_frames(
            time, 
            sr=self.sample_rate,
            hop_length=512
        )
        
        if 0 <= frame < self.chroma.shape[1]:
            return self.chroma[:, frame]
        return np.zeros(12)
