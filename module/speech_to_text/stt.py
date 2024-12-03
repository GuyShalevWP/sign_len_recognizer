import pyaudio
import speech_recognition as sr
import threading


class SpeechToText:
    def __init__(self):
        # Initialize PyAudio and speech recognizer
        self.p = pyaudio.PyAudio()
        self.recognizer = sr.Recognizer()
        self.stereo_mix_index = None
        self.running = False
        self.transcription_callback = None

    def is_stereo_mix_enabled(self):
        """
        Check if Stereo Mix is enabled in audio devices.
        """
        for i in range(self.p.get_device_count()):
            if "Stereo Mix" in self.p.get_device_info_by_index(i).get('name', ''):
                self.stereo_mix_index = i
                return True
        return False

    def listen_task(self):
        """
        Task to continuously listen for audio and process it.
        """
        with sr.Microphone(device_index=self.stereo_mix_index) as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=1)
            self.recognizer.pause_threshold = 0.8

            while self.running:
                try:
                    # Capture audio chunk
                    audio_chunk = self.recognizer.listen(source, timeout=None)

                    # Process the audio chunk in the same thread
                    try:
                        text = self.recognizer.recognize_google(audio_chunk)
                        if self.transcription_callback:
                            self.transcription_callback(text)
                    except sr.UnknownValueError:
                        pass  # Ignore unrecognized speech
                    except sr.RequestError:
                        pass  # Ignore API errors

                except Exception as e:
                    print(f"Error during listening: {e}")

    def start(self, transcription_callback):
        """
        Start the speech-to-text process.
        """
        if not self.is_stereo_mix_enabled():
            raise RuntimeError("Stereo Mix is not enabled. Please enable it and restart.")

        self.running = True
        self.transcription_callback = transcription_callback

        # Start the listener thread
        threading.Thread(target=self.listen_task, daemon=True).start()

    def stop(self):
        """
        Stop the speech-to-text process.
        """
        self.running = False
