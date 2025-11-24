# Music Analyzer Project - Copilot Instructions

This project is a Python-based music analyzer application that analyzes audio files and provides:
- Real-time piano visualization with keys pressed in sync with the music
- Tempo detection and beat synchronization
- Audio playback controls (play/pause)
- Sheet music generation from detected notes
- Chord progression detection and display

## Technology Stack
- **Audio Analysis**: librosa with PYIN algorithm for high-accuracy pitch detection, numpy
- **GUI/Visualization**: tkinter with custom canvas drawing
- **Music Theory**: music21 for sheet music and chord detection
- **Audio Playback**: pygame for audio control

## Key Features
- **PYIN Algorithm**: Uses librosa's Probabilistic YIN algorithm for superior pitch detection accuracy
- **Note Duration Tracking**: Each note's duration is tracked for realistic visualization
- **Confidence Filtering**: Only high-confidence notes (>60% probability) are displayed
- **Real-time Chord Display**: Shows current chord and notes above the piano keyboard

## Project Structure
- `main.py`: Main application with GUI
- `audio_analyzer.py`: Audio analysis and pitch detection
- `piano_visualizer.py`: Virtual piano keyboard visualization
- `sheet_music_generator.py`: Sheet music generation
- `chord_detector.py`: Chord identification
- `requirements.txt`: Python dependencies
- `README.md`: Setup and usage instructions

## Development Guidelines
- Use type hints for all function signatures
- Follow PEP 8 style guidelines
- Add docstrings to all classes and functions
- Handle audio file errors gracefully
- Optimize audio processing for real-time performance

## Progress
- [x] Created copilot-instructions.md
- [x] Project requirements clarified
- [x] Project scaffolded (all Python modules created)
- [x] Features implemented (audio analysis, piano visualization, sheet music, chord detection)
- [x] Python environment configured (venv)
- [x] Dependencies installed (librosa, pygame, music21, numpy, scipy)
- [x] Documentation completed (README.md with full instructions)
