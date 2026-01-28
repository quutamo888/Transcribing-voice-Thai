
import sys
import multiprocessing
import logging

# Critical for PyInstaller on Windows
if sys.platform == 'win32':
    multiprocessing.freeze_support()

def main():
    if "--server" in sys.argv:
        try:
            from asr_server import run_server
            run_server()
        except ImportError as e:
            print(f"Error importing server: {e}")
            import traceback
            traceback.print_exc()
    else:
        # GUI Mode
        logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
        logging.info("Starting Typhoon ASR App...")
        
        try:
            from gui_app import App
            app = App()
            app.update_ui()
            app.mainloop()
        except Exception as e:
            logging.error(f"App Crash: {e}")
            input("Press Enter to exit...")

if __name__ == "__main__":
    main()
