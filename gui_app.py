
import customtkinter as ctk
import threading
import queue
import time
import logging
from audio_recorder import AudioRecorder
from asr_engine import TyphoonASR

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Typhoon Thai ASR Real-time")
        self.geometry("800x600")

        # Layout configuration
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Header
        self.header = ctk.CTkLabel(self, text="Typhoon ASR Real-time (Thai)", font=("Roboto", 24))
        self.header.grid(row=0, column=0, padx=20, pady=20, sticky="ew")

        # Text Area
        self.textbox = ctk.CTkTextbox(self, font=("Segoe UI", 18), wrap="word") 
        # Segoe UI is good for Thai. if not available, it usually falls back.
        self.textbox.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="nsew")

        # Control Panel
        self.control_frame = ctk.CTkFrame(self)
        self.control_frame.grid(row=2, column=0, padx=20, pady=20, sticky="ew")
        self.control_frame.grid_columnconfigure((0, 1), weight=1)

        self.start_button = ctk.CTkButton(self.control_frame, text="Start Recording", command=self.start_recording)
        self.start_button.grid(row=0, column=0, padx=10, pady=20)

        self.stop_button = ctk.CTkButton(self.control_frame, text="Stop Recording", command=self.stop_recording, state="disabled", fg_color="red")
        self.stop_button.grid(row=0, column=1, padx=10, pady=20)
        
        self.file_button = ctk.CTkButton(self.control_frame, text="Select File (No Mic)", command=self.select_file, fg_color="green")
        self.file_button.grid(row=0, column=2, padx=10, pady=20)

        self.restart_server_button = ctk.CTkButton(self.control_frame, text="Restart Server", command=self.restart_server, fg_color="gray")
        self.restart_server_button.grid(row=0, column=3, padx=10, pady=20)
        
        self.restart_server_button = ctk.CTkButton(self.control_frame, text="Restart Server", command=self.restart_server, fg_color="gray")
        self.restart_server_button.grid(row=0, column=3, padx=10, pady=20)

        # Audio Level Visualizer
        self.viz_label = ctk.CTkLabel(self, text="Mic Level:")
        self.viz_label.grid(row=3, column=0, padx=20, pady=(10,0), sticky="w")
        
        self.volume_bar = ctk.CTkProgressBar(self, width=400)
        self.volume_bar.grid(row=4, column=0, padx=20, pady=(0, 20), sticky="ew")
        self.volume_bar.set(0)

        # Status Label
        self.status_label = ctk.CTkLabel(self, text="Status: Ready (Model loading...)", text_color="gray")
        self.status_label.grid(row=5, column=0, padx=20, pady=(0, 10))

        # Core Components
        self.audio_recorder = None
        self.asr_engine = None
        self.result_queue = queue.Queue()
        self.is_running = False
        
        # Buffer to hold audio for processing
        self.audio_buffer = []
        # Process every ~1 seconds of audio
        self.MAX_DURATION = 1  
        self.start_time = None
        
        # Start initialization in background
        threading.Thread(target=self.initialize_engine, daemon=True).start()
        
        # Start visualizer update loop
        self.update_visualizer()

    def update_visualizer(self):
        if self.is_running and self.audio_recorder:
            vol = self.audio_recorder.get_volume()
            # Smooth animation could go here, but raw update is fine for now
            self.volume_bar.set(min(vol * 5, 1.0)) # Scale up bit for visibility
        else:
            self.volume_bar.set(0)
        
        self.after(50, self.update_visualizer)

    def initialize_engine(self):
        try:
            self.asr_engine = TyphoonASR()
            self.status_label.configure(text="Status: Ready (Model Loaded)")
        except Exception as e:
            self.status_label.configure(text=f"Status: Error loading model - {str(e)}")
            logging.error(f"Error initializing engine: {e}")

    def select_file(self):
        if not self.asr_engine:
             return
            
        file_path = ctk.filedialog.askopenfilename(filetypes=[("Audio Files", "*.wav;*.mp3;*.m4a;*.mp4;*.flac")])
        if file_path:
            self.status_label.configure(text=f"Status: Transcribing {os.path.basename(file_path)}...")
            threading.Thread(target=self.process_file, args=(file_path,), daemon=True).start()

    def process_file(self, file_path):
        try:
            text = self.asr_engine.transcribe_file(file_path)
            if text:
                self.result_queue.put(f"\n[File: {os.path.basename(file_path)}]:\n{text}\n")
            else:
                self.result_queue.put(f"\n[File]: No text transcribed.\n")
            self.status_label.configure(text="Status: Ready")
        except Exception as e:
            self.result_queue.put(f"\n[Error]: {e}\n")
            self.status_label.configure(text="Status: Error")

    def start_recording(self):
        if not self.asr_engine:
            self.status_label.configure(text="Status: Please wait for model to load...")
            return

        try:
            self.is_running = True
            self.start_button.configure(state="disabled")
            self.stop_button.configure(state="normal")
            
            # Start Recorder
            self.audio_recorder = AudioRecorder()
            self.audio_recorder.start_recording()
            
            self.status_label.configure(text="Status: Recording...")
            
            # Start UI update loop
            self.after(100, self.update_ui)
            
            # Start Processing Thread
            threading.Thread(target=self.process_audio_loop, daemon=True).start()
            
        except Exception as e:
            logging.error(f"Start Error: {e}")
            self.status_label.configure(text=f"Status: Error - {e}")

    def stop_recording(self):
        self.is_running = False
        if self.audio_recorder:
            self.audio_recorder.stop_recording()
        
        self.start_button.configure(state="normal")
        self.stop_button.configure(state="disabled")
        self.status_label.configure(text="Status: Stopped")

    def process_audio_loop(self):
        """
        Background thread to read audio chunks and send to ASR.
        """
        self.audio_buffer = []
        self.start_time = time.time()
        
        while self.is_running:
            if not self.audio_recorder:
                time.sleep(0.1)
                continue
            
            try:
                # Get chunk from recorder queue
                chunk = self.audio_recorder.audio_queue.get(timeout=0.5)
                self.audio_buffer.append(chunk)
                
                # Check duration
                elapsed = time.time() - self.start_time
                if elapsed >= self.MAX_DURATION:
                    # Process accumulated buffer
                    # Combine chunks
                    full_audio = b''.join(self.audio_buffer)
                    
                    # Transcribe
                    # logging.info(f"Transcribing chunk {len(full_audio)} bytes...")
                    text = self.asr_engine.transcribe(full_audio)
                    
                    if text and hasattr(text, 'strip') and len(text.strip()) > 0:
                        self.result_queue.put(text + " ")
                    
                    # Reset buffer
                    self.audio_buffer = []
                    self.start_time = time.time()
                    
            except queue.Empty:
                continue
            except Exception as e:
                logging.error(f"Process Loop Error: {e}")

    def update_ui(self):
        while not self.result_queue.empty():
            try:
                text = self.result_queue.get_nowait()
                if text:
                    self.textbox.insert("end", text + " ")
                    self.textbox.see("end")
            except queue.Empty:
                break
        
        self.after(100, self.update_ui)

    def restart_server(self):
        if self.asr_engine:
            self.status_label.configure(text="Status: Restarting Server...")
            # Terminate and wait bit
            if self.asr_engine.server_process:
                self.asr_engine.server_process.terminate()
                self.asr_engine.server_process = None
            
            time.sleep(1)
            threading.Thread(target=self.init_server_thread, daemon=True).start()

    def init_server_thread(self):
         try:
            self.asr_engine.start_server()
             # Update status on main thread effectively (though configure is thread-safe in ctk usually)
            self.status_label.configure(text="Status: Server Restarted.")
         except Exception as e:
            self.status_label.configure(text=f"Status: Restart Failed - {e}")

if __name__ == "__main__":
    app = App()
    app.update_ui() # Start the UI update loop
    app.mainloop()
