import pyaudio
import speech_recognition as sr
import os

# Initialize PyAudio
p = pyaudio.PyAudio()

# Function to check if Stereo Mix is enabled
def is_stereo_mix_enabled():
    for i in range(p.get_device_count()):
        if "Stereo Mix" in p.get_device_info_by_index(i).get('name', ''):
            print("Stereo Mix found and enabled.")
            return True
    return False

# Function to enable Stereo Mix
def enable_stereo_mix():
    print("Please enable Stereo Mix in Windows Sound Settings manually.")
    os.system("control mmsys.cpl sounds")  # Opens Sound settings for user to enable Stereo Mix

# Initialize recognizer
recognizer = sr.Recognizer()
# recognizer.pause_threshold = 0.5  # Reduce to capture shorter pauses
# recognizer.phrase_time_limit = 0.2  # Limit phrase time for faster response
# recognizer.phrase_threshold = 0.3  # Limit phrase time for faster response

# Function to process audio and print each word as it's recognized
def process_audio(recognizer, audio_data):
    try:
        text = recognizer.recognize_google(audio_data)
        words = text.split()

        print(f"TEST: {text}")
        print(f"TEST: {words}")
        
        # Print each word individually
        for word in words:
            print("Transcription:", word)

    except sr.UnknownValueError:
        print("Could not understand audio")
    except sr.RequestError as e:
        print("Error with the request:", e)

# Main function to start background listening and transcription
def start_real_time_transcription():
    # Find and use Stereo Mix as the audio source
    for i in range(p.get_device_count()):
        device_info = p.get_device_info_by_index(i)
        if "Stereo Mix" in device_info.get('name', ''):
            print(f"Using device: {device_info['name']}")
            
            # Set the microphone using the device index
            source = sr.Microphone(device_index=i)
            
            # Adjust for ambient noise
            with source:
                recognizer.adjust_for_ambient_noise(source)
            print("Starting real-time transcription... Press Ctrl+C to stop.")
            
            # Start background listening
            stop_listening = recognizer.listen_in_background(source, process_audio)

            try:
                while True:
                    pass  # Keep the script running
            except KeyboardInterrupt:
                print("Stopping transcription.")
                stop_listening()  # Stop background listening
                return

# Main application flow
if __name__ == "__main__":
    if not is_stereo_mix_enabled():
        enable_stereo_mix()
        print("Please enable Stereo Mix and rerun the program.")
    else:
        start_real_time_transcription()