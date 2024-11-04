import pyaudio
import speech_recognition as sr
import os
import time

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
recognizer.pause_threshold = 0.5  # Reduce to capture shorter pauses
recognizer.phrase_time_limit = 2  # Limit phrase time for faster response

# Buffer to store recognized words
word_buffer = []
# Timestamp of the last received audio
last_audio_time = time.time()

# Function to process audio and print words every 6 or if 3 seconds have passed
def process_audio(recognizer, audio_data):
    global word_buffer, last_audio_time
    try:
        text = recognizer.recognize_google(audio_data)
        words = text.split()
        
        # Update the last audio timestamp
        last_audio_time = time.time()
        
        # Add words to the buffer
        word_buffer.extend(words)

        print(f"TEST: {text}")
        print(f"TEST: {words}")
        print(f"TEST: {word_buffer}")

        # Print and clear buffer every 6 words
        while len(word_buffer) >= 6:
            print("Transcription:", ' '.join(word_buffer[:6]))
            word_buffer = word_buffer[6:]

    except sr.UnknownValueError:
        pass
        # print("Could not understand audio")
    except sr.RequestError as e:
        print("Error with the request:", e)

# Main function to start background listening and transcription
def start_real_time_transcription():
    global last_audio_time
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
                    # Check if 3 seconds have passed without audio
                    if word_buffer and (time.time() - last_audio_time > 1):
                        print("Transcription:", ' '.join(word_buffer))
                        word_buffer.clear()
                    time.sleep(0.1)  # Slight delay to reduce CPU usage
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
