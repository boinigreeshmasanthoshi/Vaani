from gtts import gTTS

def speak(text):

    tts = gTTS(text)

    tts.save("output.mp3")

    return "output.mp3"