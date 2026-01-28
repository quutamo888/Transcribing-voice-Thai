
import pyaudio

p = pyaudio.PyAudio()

print("Available Audio Devices:")
info = p.get_host_api_info_by_index(0)
numdevices = info.get('deviceCount')

input_devices = []
for i in range(0, numdevices):
    if (p.get_device_info_by_host_api_device_index(0, i).get('maxInputChannels')) > 0:
        dev_info = p.get_device_info_by_host_api_device_index(0, i)
        print(f"ID {i}: {dev_info.get('name')} (Channels: {dev_info.get('maxInputChannels')})")
        input_devices.append(i)

if not input_devices:
    print("\nNO MICROPHONE FOUND! Please connect a microphone.")
else:
    print(f"\nFound {len(input_devices)} input device(s).")
    default_device = p.get_default_input_device_info()
    print(f"Default Input Device: ID {default_device['index']} - {default_device['name']}")

p.terminate()
