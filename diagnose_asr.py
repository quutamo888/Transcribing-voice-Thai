
import numpy as np
import soundfile as sf
import subprocess
import sys
import os
import time
import threading

def reader(pipe, name):
    while True:
        line = pipe.readline()
        if not line: break
        print(f"[{name}] {line.strip()}")

# Create dummy wav
sr = 16000
wav_path = os.path.abspath('debug_silence.wav')
audio = np.random.uniform(-0.1, 0.1, 16000).astype(np.float32)
sf.write(wav_path, audio, sr)

print(f"Created {wav_path}")

print("Starting asr_server.py...")
proc = subprocess.Popen([sys.executable, 'asr_server.py'], 
                        stdin=subprocess.PIPE, 
                        stdout=subprocess.PIPE, 
                        stderr=subprocess.PIPE, 
                        text=True, 
                        bufsize=1)

# Start stderr reader
t = threading.Thread(target=reader, args=(proc.stderr, "STDERR"), daemon=True)
t.start()

print("Waiting for READY...")
while True:
    line = proc.stdout.readline()
    print(f"[STDOUT] {line.strip()}")
    if "READY" in line:
        break
    if not line and proc.poll() is not None:
        print("Server died!")
        sys.exit(1)

print(f"Sending {wav_path}...")
proc.stdin.write(wav_path + "\n")
proc.stdin.flush()

print("Waiting for result...")
start = time.time()
while time.time() - start < 20: # Wait up to 20s
    line = proc.stdout.readline()
    if line:
        print(f"[RESULT] {line.strip()}")
        break
    
    if proc.poll() is not None:
        print("Server died during transcription!")
        break
    time.sleep(0.1)

proc.terminate()
