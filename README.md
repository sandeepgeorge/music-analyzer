# Music Analyzer - Piano Visualizer

A Python application that analyzes audio files and visualizes piano keys being pressed in real-time, synchronized with the music. Features include tempo detection, beat visualization, sheet music generation, and chord progression detection.

![Piano Visualizer Demo](https://img.shields.io/badge/Python-3.8+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

## ✨ Features

- 🎹 **Real-time Piano Visualization**: Virtual 88-key piano keyboard with keys highlighted as notes are played
- 🎵 **Piano-Optimized Audio Analysis**: High-accuracy pitch detection with harmonic filtering specifically tuned for piano
- 🥁 **Tempo Detection**: Automatic beat detection with visual beat indicator
- ⏯️ **Playback Controls**: Play, pause, and seek through audio files
- 📄 **Sheet Music Generation**: Automatically generate musical notation from detected notes
- 🎸 **Chord Detection**: Identify and display chord progressions in real-time above the piano
- 🎨 **Interactive GUI**: Clean, user-friendly interface built with tkinter
- 🔍 **Harmonic Filtering**: Advanced algorithm removes overtones and harmonics for cleaner note detection

## Requirements

- Python 3.8 or higher
- Windows, macOS, or Linux

## Installation

1. **Clone or download this repository**

2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Additional Setup** (Optional):
   
   For sheet music PNG generation, you can install LilyPond:
   - **Windows**: Download from [lilypond.org](https://lilypond.org/download.html)
   - **macOS**: `brew install lilypond`
   - **Linux**: `sudo apt-get install lilypond`

## 🚀 Usage

1. **Run the application**:
   ```bash
   python main.py
   ```

2. **Load an audio file**:
   - Click "Load Audio File"
   - Select an audio file (MP3, WAV, FLAC, or OGG)
   - **Try the included sample**: `samples/yanni.mp3`
   - Wait for the analysis to complete

3. **Play and visualize**:
   - Click "Play" to start playback
   - Watch the piano keys light up in sync with the music
   - The beat indicator pulses on each detected beat
   - Use the progress bar to seek to different parts of the song

4. **Generate sheet music**:
   - Click "Generate Sheet Music" to create musical notation
   - Sheet music is saved in the `output` folder as MusicXML format

5. **View chord progression**:
   - Click "Show Chords" to detect and display chords
   - Chord information appears in the info panel below

## Supported Audio Formats

- MP3
- WAV
- FLAC
- OGG
- And other formats supported by librosa/soundfile

## 📁 Project Structure

```
MusicAnalyzer/
├── main.py                   # Main application and GUI
├── audio_analyzer.py         # Audio analysis and pitch detection
├── piano_visualizer.py       # Piano keyboard visualization
├── sheet_music_generator.py  # Sheet music generation
├── chord_detector.py         # Chord identification
├── verify_notes.py           # Verification tool for debugging
├── requirements.txt          # Python dependencies
├── README.md                 # This file
├── LICENSE                   # MIT License
├── .gitignore               # Git ignore rules
├── samples/                  # Sample audio files
│   └── yanni.mp3            # Included demo track
└── output/                   # Generated sheet music (created automatically)
```

## 🎯 How It Works

1. **Audio Loading**: The application loads audio files using librosa, which converts them to a suitable format for analysis.

2. **Piano-Optimized Pitch Detection**: 
   - Uses librosa's **piptrack** algorithm with piano-specific parameters
   - High-resolution FFT (4096) for accurate frequency detection
   - Smaller hop length (256) for precise timing
   - Optimized for full piano range (A0 to C8)

3. **Harmonic Filtering**: 
   - Detects and removes overtones/harmonics (2x, 3x, 4x frequencies)
   - Cross-validates with chromagram for pitch class accuracy
   - Filters spurious isolated notes
   - Keeps only fundamental frequencies (actual played notes)

4. **Note Mapping**: Detected frequencies are converted to MIDI notes (rounded to nearest semitone) and mapped to piano keys (A0 to C8).

5. **Duration Tracking**: The system tracks each note's start time, end time, and duration for realistic visualization.

6. **Tempo Analysis**: Beat tracking algorithms detect the tempo and beat positions for synchronization.

7. **Visualization**: A tkinter canvas renders an 88-key piano keyboard, highlighting keys for the exact duration of each note.

8. **Music Theory**: The music21 library analyzes note patterns to generate sheet music and identify chord progressions.

## 🔧 Technical Details

### Audio Analysis - Piano-Optimized Algorithm
- **Pitch Detection**: librosa.piptrack with piano-specific tuning
  - **n_fft**: 4096 (high frequency resolution for piano harmonics)
  - **hop_length**: 256 (precise timing for fast passages)
  - **threshold**: 0.4 (filters weak harmonics and noise)
- **Frequency Range**: A0 (27.5 Hz) to C8 (4186 Hz) - Complete 88-key piano range
- **Harmonic Filtering**: Removes overtones using frequency ratio analysis
- **Chromagram Validation**: Cross-validates pitches with CQT-based chroma features
- **Minimum Note Duration**: 100ms (filters transient noise)
- **Duration Tracking**: Each note's exact start time, end time, and duration
- **Onset Detection**: Enhanced onset detection with backtracking for accurate timing
- **Spurious Note Removal**: Filters isolated notes unlikely to be real music
- **Tempo Detection**: librosa.beat.beat_track for rhythm analysis

### Piano Visualization
- **88 Keys**: Full piano range from A0 (MIDI 21) to C8 (MIDI 108)
- **52 White Keys**: Natural notes (C, D, E, F, G, A, B)
- **36 Black Keys**: Sharps/flats (C#, D#, F#, G#, A#)
- **Real-time Update**: 60 FPS visualization refresh rate
- **Duration-Based Display**: Keys stay lit for exact note duration
- **Beat Indicator**: Visual metronome synced to detected tempo
- **Chord Display**: Real-time chord names and notes shown above keyboard

### Chord Detection
- Supports major, minor, diminished, augmented chords
- Extended chords: major7, minor7, dominant7, diminished7
- Suspended chords: sus2, sus4
- Pattern matching algorithm for chord identification
- Real-time display during playback

## ⚠️ Troubleshooting

### "Import could not be resolved" errors
Run: `pip install -r requirements.txt`

### No sound during playback
- Ensure pygame is properly installed
- Check system audio settings
- Try a different audio file format

### Wrong notes being detected
- **Works best with**: Piano recordings, clear melodic instruments
- **Optimized for**: Piano-specific audio with typical harmonic structure
- **May show wrong notes with**: Heavy effects, distortion, or non-piano instruments
- **Try**: Using the verification script: `python verify_notes.py <audio_file>`
- **Tip**: Higher quality audio files (WAV/FLAC) work better than compressed MP3

### Too many/too few notes
- Algorithm is tuned for piano with magnitude threshold of 0.4
- Minimum note duration: 100ms
- Uses harmonic filtering to reduce false positives
- Check console output for detection statistics

### Sheet music generation fails
- Ensure music21 is installed: `pip install music21`
- For PNG output, install LilyPond

## 📊 Verification Tool

Use the included verification script to debug note detection:

```bash
python verify_notes.py <audio_file>
```

This shows:
- Timeline of all detected notes
- Duration and magnitude statistics
- Most common notes
- Warnings about potential issues (weak notes, isolated notes, etc.)

## Performance Tips

- Shorter audio files (< 5 minutes) analyze faster
- Lower sample rate audio files load quicker
- Close other audio applications during playback

## 🚀 Future Enhancements

- MIDI export functionality
- Multi-track visualization
- Real-time microphone input
- Custom piano key range selection
- Adjustable note detection sensitivity slider
- Key signature detection
- Multiple visualization themes
- Support for other instruments beyond piano
- Spectrogram view
- Note velocity detection

## 📦 Dependencies

- **librosa**: Audio analysis and feature extraction
- **numpy**: Numerical computations
- **pygame**: Audio playback
- **music21**: Music theory and notation
- **tkinter**: GUI framework (included with Python)
- **scipy**: Scientific computing (dependency of librosa)

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request. For major changes, please open an issue first to discuss what you would like to change.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 🙏 Acknowledgments

- **librosa**: Powerful audio analysis library
- **music21**: Comprehensive music theory toolkit
- **pygame**: Simple and effective audio playback
- **tkinter**: Built-in Python GUI framework
- Thanks to all contributors and users!

## 📧 Contact

Feel free to reach out with questions, suggestions, or feedback!

---

**Enjoy analyzing and visualizing music! 🎵🎹**

*Made with ❤️ for music lovers and developers*
