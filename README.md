# Lingua Translator

A lightweight browser-based translator for English, Kannada, Hindi, Tamil, Telugu, Malayalam, Spanish, French, German, Japanese, Arabic, and Simplified Chinese. Translate text, listen to generated speech, and download the voice as an MP3.

## Run it

1. Open a terminal in this folder.
2. Install the dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

3. Start the app:

   ```powershell
   python translator.py
   ```

4. Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your browser.

Translation uses Google's online translation service, and audio is generated through Google Text-to-Speech (gTTS); both need an internet connection. Kannada results are checked to ensure they use Kannada script rather than another Indic script. Text is limited to 500 characters per request. No API key is required.
