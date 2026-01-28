
print("Importing typhoon_asr...")
try:
    from typhoon_asr import transcribe
    print("Successfully imported typhoon_asr.")
except ImportError as e:
    print(f"Failed to import typhoon_asr: {e}")
    exit(1)

print("Test complete (Model loading will be tested with actual inference later to save time/bandwidth now if not needed, but import is key).")
