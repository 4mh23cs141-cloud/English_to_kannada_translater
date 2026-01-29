# English to Kannada Translator

A simple GUI application to translate English text to Kannada using Google Translate.

## Features

- **Easy-to-use Interface**: Simple and intuitive GUI built with tkinter
- **Real-time Translation**: Translate English text to Kannada instantly
- **Copy to Clipboard**: Easily copy translations to clipboard
- **Clear Function**: Clear both input and output fields
- **Auto-translate**: Optional auto-translation as you type for short texts
- **Threading**: Non-blocking UI during translation operations

## Requirements

- Python 3.6+
- googletrans library

## Installation

1. Navigate to the project directory:
```bash
cd English_to_kannada_translater
```

2. Install required packages:
```bash
pip install -r requirements.txt
```

## Usage

Run the application:
```bash
python translator.py
```

1. Enter English text in the input field
2. Click the "Translate" button to translate to Kannada
3. The Kannada translation will appear in the output field
4. Click "Copy Translation" to copy the result to clipboard
5. Click "Clear" to clear both fields

## How It Works

The translator uses Google Translate API (via googletrans library) to provide accurate translations from English to Kannada. The translation happens in a separate thread to keep the UI responsive.

## License

Free to use for personal and educational purposes.
