from io import BytesIO

import requests
from flask import Flask, jsonify, render_template, request, send_file
from gtts import gTTS
from gtts.tts import gTTSError


app = Flask(__name__)

LANGUAGES = {
    "en": {"name": "English", "speech": "en"},
    "kn": {"name": "Kannada", "speech": "kn"},
    "hi": {"name": "Hindi", "speech": "hi"},
    "ta": {"name": "Tamil", "speech": "ta"},
    "te": {"name": "Telugu", "speech": "te"},
    "ml": {"name": "Malayalam", "speech": "ml"},
    "es": {"name": "Spanish", "speech": "es"},
    "fr": {"name": "French", "speech": "fr"},
    "de": {"name": "German", "speech": "de"},
    "ja": {"name": "Japanese", "speech": "ja"},
    "ar": {"name": "Arabic", "speech": "ar"},
    "zh-CN": {"name": "Chinese (Simplified)", "speech": "zh-CN"},
}
MAX_TEXT_LENGTH = 500
TRANSLATION_URL = "https://translate.googleapis.com/translate_a/single"


@app.get("/")
def home():
    return render_template("index.html", languages=LANGUAGES)


@app.post("/api/translate")
def translate():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="Provide translation details as a JSON object."), 400
    text = data.get("text", "").strip() if isinstance(data.get("text"), str) else ""
    source = data.get("source")
    target = data.get("target")

    if not text:
        return jsonify(error="Enter some text to translate."), 400
    if len(text) > MAX_TEXT_LENGTH:
        return jsonify(error=f"Text must be {MAX_TEXT_LENGTH} characters or fewer."), 400
    if not isinstance(source, str) or not isinstance(target, str):
        return jsonify(error="Choose a supported source and target language."), 400
    if source not in LANGUAGES or target not in LANGUAGES:
        return jsonify(error="Choose a supported source and target language."), 400
    if source == target:
        return jsonify(error="Choose two different languages."), 400

    try:
        response = requests.get(
            TRANSLATION_URL,
            params={
                "client": "gtx",
                "sl": source,
                "tl": target,
                "dt": "t",
                "q": text,
            },
            timeout=15,
        )
        response.raise_for_status()
        result = response.json()
    except (requests.RequestException, ValueError):
        app.logger.exception("Translation service request failed")
        return jsonify(error="Translation service is unavailable. Please try again."), 502

    translated_text = ""
    if isinstance(result, list) and result and isinstance(result[0], list):
        translated_text = "".join(
            segment[0]
            for segment in result[0]
            if isinstance(segment, list) and segment and isinstance(segment[0], str)
        ).strip()
    if not isinstance(translated_text, str) or not translated_text.strip():
        return jsonify(error="The translation service returned an invalid result."), 502
    if target == "kn" and not any("\u0c80" <= character <= "\u0cff" for character in translated_text):
        return jsonify(error="The result was not in Kannada script. Please try again."), 502

    return jsonify(translation=translated_text)


@app.post("/api/speech")
def speech():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="Provide voice details as a JSON object."), 400
    text = data.get("text", "").strip() if isinstance(data.get("text"), str) else ""
    language = data.get("language")

    if not text:
        return jsonify(error="Translate some text before creating audio."), 400
    if len(text) > MAX_TEXT_LENGTH:
        return jsonify(error=f"Text must be {MAX_TEXT_LENGTH} characters or fewer."), 400
    if language not in LANGUAGES:
        return jsonify(error="Choose a supported language for the voice."), 400

    audio = BytesIO()
    try:
        gTTS(text=text, lang=LANGUAGES[language]["speech"]).write_to_fp(audio)
    except (gTTSError, requests.RequestException, AssertionError, ValueError, RuntimeError, OSError):
        app.logger.exception("Speech generation failed")
        return jsonify(error="Voice generation failed. Check your connection and try again."), 502

    audio.seek(0)
    safe_language = language.lower().replace("-", "_")
    return send_file(
        audio,
        mimetype="audio/mpeg",
        as_attachment=False,
        download_name=f"translation-{safe_language}.mp3",
        max_age=0,
    )


if __name__ == "__main__":
    app.run(debug=False)
