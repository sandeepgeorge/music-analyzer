"""
Verify note detection accuracy - shows detected notes with timing
Run this to see exactly what notes are being picked up and when
"""
import sys
from audio_analyzer import AudioAnalyzer

def verify_detection(audio_file):
    """Verify what notes are being detected"""
    print(f"Analyzing: {audio_file}")
    print("=" * 70)
    
    # Analyze the audio
    analyzer = AudioAnalyzer(audio_file)
    
    if not analyzer.note_events:
        print("\nNo notes detected!")
        return
    
    # Group notes by time windows for easier reading
    print("\nDetected Notes Timeline:")
    print("-" * 70)
    
    time_windows = []
    current_window = []
    window_start = 0
    window_size = 1.0  # 1 second windows
    
    for event in analyzer.note_events:
        if event['time'] < window_start + window_size:
            current_window.append(event)
        else:
            if current_window:
                time_windows.append((window_start, current_window))
            window_start = int(event['time'])
            current_window = [event]
    
    if current_window:
        time_windows.append((window_start, current_window))
    
    # Display notes by time window
    for window_start, notes in time_windows:
        print(f"\n{window_start:.1f}s - {window_start + 1.0:.1f}s:")
        for note in notes:
            print(f"  {note['note_name']:>4} at {note['time']:6.2f}s (dur: {note['duration']:.2f}s, "
                  f"mag: {note['magnitude']:.2f}, key: {note['piano_key']})")
    
    # Statistics
    print("\n" + "=" * 70)
    print("STATISTICS:")
    print(f"Total notes: {len(analyzer.note_events)}")
    
    # Note frequency distribution
    from collections import Counter
    note_names = [e['note_name'][:-1] for e in analyzer.note_events]  # Remove octave
    note_counts = Counter(note_names)
    
    print(f"\nMost common notes:")
    for note, count in note_counts.most_common(10):
        print(f"  {note}: {count} times")
    
    # Duration stats
    durations = [e['duration'] for e in analyzer.note_events]
    print(f"\nDuration stats:")
    print(f"  Average: {sum(durations)/len(durations):.3f}s")
    print(f"  Min: {min(durations):.3f}s")
    print(f"  Max: {max(durations):.3f}s")
    
    # Check for potential issues
    print("\nPotential Issues Check:")
    very_short = [e for e in analyzer.note_events if e['duration'] < 0.1]
    if very_short:
        print(f"  ⚠ {len(very_short)} very short notes (<0.1s) - might be noise")
    
    very_weak = [e for e in analyzer.note_events if e['magnitude'] < 0.5]
    if very_weak:
        print(f"  ⚠ {len(very_weak)} weak magnitude notes (<0.5) - might be harmonics")
    
    isolated = []
    for i, event in enumerate(analyzer.note_events):
        has_nearby = any(
            abs(event['time'] - other['time']) < 0.5 
            for j, other in enumerate(analyzer.note_events) 
            if i != j
        )
        if not has_nearby:
            isolated.append(event)
    
    if isolated:
        print(f"  ⚠ {len(isolated)} isolated notes - might be spurious")
        for note in isolated[:5]:
            print(f"      {note['note_name']} at {note['time']:.2f}s")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python verify_notes.py <audio_file>")
        print("\nThis script shows you exactly what notes are detected,")
        print("helping you verify if they match your audio file.")
        sys.exit(1)
    
    verify_detection(sys.argv[1])
