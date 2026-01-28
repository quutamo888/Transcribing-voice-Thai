# Real-time Thai ASR GUI Walkthrough

## Overview
This application performs real-time Speech-to-Text for Thai language using the `typhoon-ai/typhoon-asr-realtime` model. It features a modern GUI built with `CustomTkinter` and supports fallback to CLI mode if the direct Python API fails (common on Windows without GPU/WSL).

## Prerequisites
- Windows (tested)
- Python 3.10+
- Microphone
- Internet connection (for initial model download)

## Installation
1.  **Environment Setup**:
    ```bash
    uv venv .venv
    source .venv/Scripts/activate
    uv pip install typhoon-asr pyaudio customtkinter numpy sounddevice
    ```

## Running the Application
Run the main script:
```bash
python main.py
```

## Usage
1.  Wait for the status to show **"Status: Ready (Model Loaded)"**. First run will download the model (~500MB+).
2.  Click **"Start Recording"**.
3.  Speak Thai into your microphone.
    - The app records in ~2-second chunks.
    - Processing might take a moment depending on your hardware (CPU vs GPU).
4.  Text will appear in the main window.
5.  Click **"Stop Recording"** to finish.

## Implementation Details
- **GUI**: `CustomTkinter` for a modern dark-mode interface.
- **Audio**: `PyAudio` captures raw audio in a background thread.
- **ASR Engine**: Wraps `typhoon-asr`.
    - **Optimization**: Loads the model once (unlike the default library wrapper).
    - **Robustness**: Includes a **Background Server** mechanism. The model loads in a separate process `asr_server.py` to avoid Windows multiprocessing issues.

## 🚀 Deployment (Run on another machine)

To run this project on a fresh Windows machine:

1.  **Copy the folder** `Transcribe_thai` to the target machine.
2.  **Double-click `setup.bat`**: This will automatically:
    *   Create a virtual environment.
    *   Install all libraries (Typhoon ASR, Lhotse, etc.).
3.  **Double-click `run.bat`**: This will launch the application.


## 📦 Building an EXE (Optional)

To compile this into a single `.exe` file for easy sharing:

1.  Run `build_exe.bat`.
2.  Wait for the process to finish (it collects many AI libraries).
3.  The result will be in the `dist` folder.
    *   Note: The first time you run the EXE on a new machine, it might still need to download the model (~500MB) to the user's cache folder.

## 🛠 Troubleshooting

*   **App won't start?** Run `setup.bat` again.
*   **"Server Error" or no text?**
    *   Click the **"Restart Server"** button in the app.
    *   Check the console window for errors.
    *   Ensure your microphone is the default device.

