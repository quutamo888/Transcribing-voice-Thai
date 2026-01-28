
import os
import time
import tempfile
import logging
import subprocess
import json
import soundfile as sf
import sounddevice as sd
import numpy as np
import librosa

class TyphoonASR:
    def __init__(self, model_name="scb10x/typhoon-asr-realtime", device='auto'):
        self.server_process = None
        self.start_server()

    def start_server(self):
        if self.server_process:
            logging.info("Server already running.")
            return

        logging.info("Starting ASR Server Process...")
        try:
             # Use the same python interpreter as the current process
            python_exe = sys.executable 
            
            cmd = []
            if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
                # Running as PyInstaller EXE
                # sys.executable points to the .exe itself
                cmd = [python_exe, "--server"]
            else:
                # Running in Development (script)
                cmd = [python_exe, "main.py", "--server"]

            self.server_process = subprocess.Popen(
                cmd,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE, # Capture stderr for logging
                text=True,
                bufsize=1 # Line buffered
            )
            
            # Start stderr reader in separate thread
            def log_stderr(pipe):
                for line in iter(pipe.readline, ''):
                    logging.info(f"[ASR_SERVER_ERR] {line.strip()}")
            
            import threading
            target = threading.Thread(target=log_stderr, args=(self.server_process.stderr,), daemon=True)
            target.start()

            # Wait for "READY" signal
            logging.info("Waiting for ASR Server to be READY...")
            while True:
                line = self.server_process.stdout.readline()
                if not line:
                    break
                if "READY" in line:
                    logging.info("ASR Server is READY.")
                    break
                # Forward other logs
                if "[ASR_SERVER]" in line:
                    logging.info(f"Server Init: {line.strip()}")

        except Exception as e:
            logging.error(f"Failed to start ASR Server: {e}")
            self.server_process = None

    def transcribe(self, audio_data, sample_rate=16000):
        # Convert audio data to file
        if isinstance(audio_data, bytes):
            audio_data = np.frombuffer(audio_data, dtype=np.int16).astype(np.float32) / 32768.0

        fd, tmp_filename = tempfile.mkstemp(suffix=".wav")
        os.close(fd)
        
        try:
            # Resample if needed
            target_sr = 16000
            if sample_rate != target_sr:
                audio_data = librosa.resample(audio_data, orig_sr=sample_rate, target_sr=target_sr)
            
            # Normalize
            max_val = np.max(np.abs(audio_data))
            if max_val > 0:
                audio_data = audio_data / (max_val + 1e-8)
            
            sf.write(tmp_filename, audio_data, target_sr)
            
            return self.transcribe_file(tmp_filename)

        except Exception as e:
            logging.error(f"Prepare Error: {e}")
            return ""
        finally:
            if os.path.exists(tmp_filename):
                try:
                    os.remove(tmp_filename)
                except:
                    pass

    def transcribe_file(self, file_path):
        if not self.server_process:
            logging.error("Server process not running.")
            return ""
        
        try:
            # Send path to server
            # logging.info(f"Sending to server: {file_path}")
            self.server_process.stdin.write(file_path + "\n")
            self.server_process.stdin.flush()
            
            # Read response
            response_line = self.server_process.stdout.readline()
            if not response_line:
                logging.error("Server closed connection.")
                return ""
            
            result = json.loads(response_line)
            if "error" in result:
                logging.error(f"Server Error: {result['error']}")
                return ""
            
            return result.get("text", "")

        except Exception as e:
            logging.error(f"IPC Error: {e}")
            return ""

    def terminate(self):
        if self.server_process:
            self.server_process.terminate()
            self.server_process = None

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asr = TyphoonASR()
    print("Transcribing test...")
    # Add test logic if needed
    asr.terminate()
