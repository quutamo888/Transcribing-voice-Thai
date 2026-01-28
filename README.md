# Typhoon Thai ASR Real-time

A real-time Speech-to-Text application for Thai language, powered by [Typhoon ASR](https://huggingface.co/scb10x/typhoon-asr-realtime).

## Features
*   **Real-time Transcription**: Transcribe Thai speech from your microphone instantly.
*   **File Support**: Transcribe .wav, .mp3, etc.
*   **Persistent Server**: Runs the AI model in a background process for high speed and Windows stability.
*   **Portable**: Can be packaged as an EXE or run from source.

## How to Run

### Method 1: Pre-built EXE (If available)
Just double-click `TyphoonASR.exe`.

### Method 2: Run from Source
1.  Run `setup.bat` to install dependencies (Python 3.10+ required).
2.  Run `run.bat` to start the app.

### Method 3: Build your own EXE
1.  Ensure you have run `setup.bat` first.
2.  Run `build_exe.bat`.
3.  The executable will be in the `dist/` folder.

## Requirements
*   Windows 10/11
*   Python 3.10 or higher
*   Internet connection (for first-time model download)
*   Microphone
