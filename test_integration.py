
import time
import logging
from audio_recorder import AudioRecorder
from asr_engine import TyphoonASR

logging.basicConfig(level=logging.INFO)

def test_integration():
    print("Initialize ASR...")
    asr = TyphoonASR() # This might take time
    
    print("Initialize Recorder...")
    recorder = AudioRecorder()
    
    print("Recording for 5 seconds... Speak something Thai!")
    recorder.start_recording()
    
    start_time = time.time()
    audio_buffer = b""
    
    try:
        while time.time() - start_time < 5:
            chunk = recorder.get_audio_chunk()
            if chunk:
                audio_buffer += chunk
            else:
                time.sleep(0.01)
    finally:
        recorder.stop_recording()
        recorder.terminate()
        
    print(f"Captured {len(audio_buffer)} bytes of audio.")
    
    print("Transcribing...")
    text = asr.transcribe(audio_buffer)
    print(f"Transcription Result: {text}")

if __name__ == "__main__":
    test_integration()
