import pyaudio
import threading
import queue
import logging
import numpy as np

class AudioRecorder:
    def __init__(self, rate=16000, chunk_size=1024, channels=1):
        self.rate = rate
        self.chunk_size = chunk_size
        self.channels = channels
        self.p = pyaudio.PyAudio()
        self.stream = None
        self.is_recording = False
        self.audio_queue = queue.Queue()
        self.thread = None
        self.current_volume = 0.0

    def start_recording(self):
        if self.is_recording:
            return

        try:
            self.stream = self.p.open(format=pyaudio.paInt16,
                                      channels=self.channels,
                                      rate=self.rate,
                                      input=True,
                                      frames_per_buffer=self.chunk_size)
            self.is_recording = True
            self.audio_queue = queue.Queue()  # Clear queue
            self.thread = threading.Thread(target=self._record_loop)
            self.thread.start()
            logging.info("Recording started.")
        except Exception as e:
            logging.error(f"Failed to start recording: {e}")
            self.is_recording = False

    def _record_loop(self):
        while self.is_recording:
            try:
                data = self.stream.read(self.chunk_size, exception_on_overflow=False)
                # Calculate volume for visualization
                audio_array = np.frombuffer(data, dtype=np.int16)
                # Use max amplitude / 32768 for rough volume (0.0 to 1.0)
                # Using simple peak amplitude is often faster/sufficient for UI viz than RMS
                if len(audio_array) > 0:
                     peak = np.max(np.abs(audio_array))
                     self.current_volume = float(peak) / 32768.0
                else:
                     self.current_volume = 0.0
                
                self.audio_queue.put(data)
            except Exception as e:
                logging.error(f"Error recording audio: {e}")
                self.current_volume = 0.0
                break

    def get_volume(self):
        """Returns current volume level between 0.0 and 1.0"""
        return self.current_volume

    def stop_recording(self):
        if not self.is_recording:
            return

        self.is_recording = False
        self.current_volume = 0.0
        if self.thread:
            self.thread.join()
        
        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
            self.stream = None
        
        logging.info("Recording stopped.")

    def get_audio_chunk(self):
        try:
            return self.audio_queue.get(timeout=0.1) # Non-blocking with timeout
        except queue.Empty:
            return None

    def terminate(self):
        self.stop_recording()
        self.p.terminate()
