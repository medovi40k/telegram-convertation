# 📁 Telegram File Converter Bot

A simple Telegram bot built with **aiogram** that converts image and audio files between popular formats.

---

## 🖼 Supported Image Conversions

- PNG → JPEG  
- JPEG → PNG  
- PNG → WEBP  
- WEBP → PNG  

## 🎵 Supported Audio Conversions

- MP3 → WAV  
- OGG → MP3  
- MP3 → OGG  

---

## 🚀 Features

- Inline keyboard to choose conversion type
- Finite-state machine (FSM) for managing user flow
- Temporary file handling
- File type validation before conversion
- Automatic cleanup after processing
- Handles RGBA → RGB conversion for JPEG output

---

## 🛠 Tech Stack

- **Python 3.9+**
- **aiogram**
- **Pillow**
- **pydub**
- **python-dotenv**
- **FFmpeg** (required for audio conversions)

---

## 📦 Installation

### 1️⃣ Clone the repository

```bash
git clone https://github.com/yourusername/telegram-file-converter-bot.git
cd telegram-file-converter-bot
```

### 2️⃣ Create virtual environment (recommended)

#### macOS / Linux
```bash
python -m venv venv
source venv/bin/activate
```

#### Windows
```bash
python -m venv venv
venv\Scripts\activate
```

### 3️⃣ Install dependencies

```bash
pip install aiogram python-dotenv pillow pydub
```

Or using requirements file:

```bash
pip install -r requirements.txt
```

---

## ⚙️ FFmpeg Installation (Required for Audio)

`pydub` requires FFmpeg installed on your system.

### Windows
- Download from: https://ffmpeg.org
- Add FFmpeg to system PATH

### macOS
```bash
brew install ffmpeg
```

### Ubuntu / Debian
```bash
sudo apt install ffmpeg
```

---

## 🔐 Configuration

Create a `.env` file in the project root directory:

```env
BOT_TOKEN=your_telegram_bot_token_here
```

You can obtain your bot token from **@BotFather** on Telegram.

---

## ▶️ Running the Bot

```bash
python bot.py
```

Or if your file has another name:

```bash
python your_filename.py
```

The bot will start polling and wait for user input.

---

## 💬 Usage Flow

1. Send `/start`
2. Select a conversion type
3. Send the file as a **document**
4. Receive the converted file

⚠️ Important:  
Files must be sent as **documents**, not as compressed photos.
