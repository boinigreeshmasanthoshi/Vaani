import io
import speech_recognition as sr


def convert_audio_to_text(audio_bytes, language_code="en-IN"):
    """
    Converts recorded audio bytes (from st.audio_input, WAV format)
    into text using Google's speech recognition API.

    Returns (text, error) - exactly one of which will be None.
    """
    recognizer = sr.Recognizer()
    try:
        with sr.AudioFile(io.BytesIO(audio_bytes)) as source:
            audio_data = recognizer.record(source)

        text = recognizer.recognize_google(audio_data, language=language_code)
        return text, None

    except sr.UnknownValueError:
        return None, "Could not understand the audio. Please speak clearly and try again."
    except sr.RequestError as e:
        return None, f"Speech recognition service is unavailable: {e}"
    except Exception as e:
        return None, f"Error processing audio: {e}"
