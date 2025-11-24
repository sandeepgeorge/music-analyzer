"""
Quick test script to verify note detection is working
"""

import sys
from audio_analyzer import AudioAnalyzer

def test_audio_file(file_path):
    """Test audio analysis on a file"""
    print(f"\nTesting: {file_path}\n")
    print("="*60)
    
    try:
        # Initialize analyzer
        analyzer = AudioAnalyzer(file_path)
        
        # Print summary
        print(f"\nDuration: {analyzer.get_duration():.2f} seconds")
        print(f"Tempo: {analyzer.get_tempo():.1f} BPM")
        print(f"Total notes detected: {len(analyzer.note_events)}")
        
        if len(analyzer.note_events) > 0:
            print("\nFirst 10 notes:")
            for i, note in enumerate(analyzer.note_events[:10]):
                print(f"  {i+1}. {note['note_name']} at {note['time']:.2f}s "
                      f"(duration: {note['duration']:.2f}s, "
                      f"confidence: {note['confidence']:.2f})")
            
            # Test getting active keys at different times
            print("\nTesting key activation:")
            test_times = [1.0, 2.0, 3.0, 5.0]
            for t in test_times:
                if t < analyzer.get_duration():
                    keys = analyzer.get_active_keys_at_time(t)
                    if keys:
                        notes = [analyzer.note_events[i]['note_name'] 
                                for i, e in enumerate(analyzer.note_events) 
                                if e['piano_key'] in keys]
                        print(f"  At {t:.1f}s: {len(keys)} keys active - {notes[:5]}")
                    else:
                        print(f"  At {t:.1f}s: No keys active")
        else:
            print("\n⚠️ WARNING: No notes detected!")
            print("This could mean:")
            print("  - The audio file is too quiet")
            print("  - The audio doesn't contain clear musical pitches")
            print("  - The audio is outside the piano frequency range")
        
        print("\n" + "="*60)
        return True
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    if len(sys.argv) > 1:
        test_audio_file(sys.argv[1])
    else:
        print("Usage: python test_detection.py <audio_file_path>")
        print("\nNo audio file provided. Please load a file through the GUI.")
