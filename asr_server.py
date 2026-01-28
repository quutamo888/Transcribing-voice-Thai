
import sys
import logging
import json
import os
import time

# Configure logging to stderr so stdout is kept clean for data
logging.basicConfig(level=logging.INFO, stream=sys.stderr, format='[ASR_SERVER] %(message)s')

def load_model():
    logging.info("Importing typhoon_asr...")
    try:
        from typhoon_asr import transcribe
        # Run a dummy transcription to force model load
        # Since the library loads model on first call in some versions or we might need to drill down
        # Looking at previous analysis, the library 'transcribe' function loads model every time.
        # Wait, if we use the library 'transcribe' function, it RE-LOADS the model every time!
        # We must use our OWN cached model logic similar to what we tried in asr_engine.py
        # BUT, to avoid "object.__init__" error on Windows main thread, we are in a separate process now!
        # So we can safely use the native NeMo code here?
        # Actually, the 'object.__init__' error usually happens when using 'multiprocessing' within a transcribed call
        # or when passing objects across process boundaries.
        # If we are in a simple script that loads model and runs it, it should be fine.
        
        # Let's import the internals to cache the model.
        import torch
        import nemo.collections.asr as nemo_asr
        
        device = 'cuda' if torch.cuda.is_available() else 'cpu'
        logging.info(f"Loading model on {device}...")
        
        # Disable NeMo logging to prevent multiprocessing lock issues on Windows
        try:
             import nemo.utils.logging as nemo_logging
             nemo_logging.setLevel(logging.CRITICAL)
        except:
             pass

        model_name = "scb10x/typhoon-asr-realtime"
        model = nemo_asr.models.ASRModel.from_pretrained(model_name=model_name, map_location=device)
        
        # Enforce evaluation mode
        model.eval()
        
        return model
    except Exception as e:
        logging.error(f"Failed to load model: {e}")
        return None

def run_server():
    if sys.platform == 'win32':
        pass

    model = load_model()
    if not model:
        sys.exit(1)
        
    logging.info(f"Model Class: {type(model).__name__}")
    logging.info("READY")
    print("READY", flush=True)

    while True:
        try:
            line = sys.stdin.readline()
            if not line:
                break
            
            file_path = line.strip()
            if not file_path:
                continue
                
            logging.info(f"Processing: {file_path}")
            
            if not os.path.exists(file_path):
                print(json.dumps({"error": "File not found"}), flush=True)
                continue

            # Transcription Logic
            # Reverting to 'audio' to capture the object.__init__ traceback
            transcriptions = model.transcribe(
                audio=[file_path], 
                batch_size=1,
                num_workers=0
            )
            
            text = ""
            if transcriptions and len(transcriptions) > 0:
                item = transcriptions[0]
                if hasattr(item, 'text'):
                     text = item.text
                else:
                     text = str(item)
            
            # Send back JSON result
            print(json.dumps({"text": text}), flush=True)

        except Exception as e:
            import traceback
            tb = traceback.format_exc()
            logging.error(f"Error during loop: {tb}")
            print(json.dumps({"error": f"{str(e)} | trace: {tb}"}), flush=True)

if __name__ == "__main__":
    run_server()
