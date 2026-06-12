# Ultimate Telugu TTS Engine

A fully-featured, multi-speaker Text-to-Speech Web Application featuring zero-dependency, copyright-free sound effects! Built with Python, Gradio, Microsoft Edge TTS, and FFmpeg.

## Features

- **Multi-Character Conversation Engine**: Write scripts like a movie director and the engine seamlessly shifts between voices.
- **Pseudo-Voices via Pitch Tuning**: Generates 6 unique actors (3 Female, 3 Male) from a core dataset using advanced pitch shifting.
- **Procedural Sound Effects Engine**: Synthesizes 100% automated and copyright-free sound effects (Phone rings, door knocks, beeps) entirely from mathematical equations using `numpy`.
- **Audio Stitching**: Uses `pydub` and `FFmpeg` to flawlessly glue distinct actors and sound effects into one continuous audio track.

## Prerequisites

1. **Python 3.10+**
2. **FFmpeg**: You must have FFmpeg installed on your system. 
   - *Windows*: Open PowerShell and run `winget install Gyan.FFmpeg`
   - *Mac*: `brew install ffmpeg`
   - *Linux*: `sudo apt install ffmpeg`

## Installation

1. Clone this repository.
2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use: .\venv\Scripts\activate
   ```
3. Install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. Start the application:
   ```bash
   python app.py
   ```
2. Open your web browser to `http://127.0.0.1:7860`.
3. Use **Tab 1** for standard single-voice synthesis.
4. Use **Tab 2** to write multi-character scripts with tags like `[SFX: phone]` and `Female 1: Hello!`.

## Technologies Used
- [Gradio](https://gradio.app/)
- [Edge-TTS](https://github.com/rany2/edge-tts)
- [Pydub](https://github.com/jiaaro/pydub)
- [Numpy](https://numpy.org/) & [Scipy](https://scipy.org/)
