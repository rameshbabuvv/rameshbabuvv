from gtts import gTTS
import os
text = input("Enter the text you want to convert to speech: ")
speech = gTTS(text=text, lang='en')
speech.save("output.mp3")
os.system("start output.mp3")  # For Windows
print("Audio file created successfully!")