import os
import tempfile
import asyncio
from pathlib import Path

from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, Router, F
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    FSInputFile,
)
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from PIL import Image
from pydub import AudioSegment

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN is not set in .env")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
router = Router()
dp.include_router(router)

CONVERSIONS = {
    "png_to_jpeg": {"label": "PNG → JPEG", "src": ".png", "dst": ".jpeg", "type": "image"},
    "jpeg_to_png": {"label": "JPEG → PNG", "src": ".jpeg", "dst": ".png", "type": "image"},
    "png_to_webp": {"label": "PNG → WEBP", "src": ".png", "dst": ".webp", "type": "image"},
    "webp_to_png": {"label": "WEBP → PNG", "src": ".webp", "dst": ".png", "type": "image"},
    "mp3_to_wav":  {"label": "MP3 → WAV", "src": ".mp3", "dst": ".wav", "type": "audio"},
    "ogg_to_mp3":  {"label": "OGG → MP3", "src": ".ogg", "dst": ".mp3", "type": "audio"},
    "mp3_to_ogg":  {"label": "MP3 → OGG", "src": ".mp3", "dst": ".ogg", "type": "audio"},
}


class ConversionState(StatesGroup):
    waiting_for_file = State()


def build_start_keyboard() -> InlineKeyboardMarkup:
    buttons = []
    for key, conv in CONVERSIONS.items():
        buttons.append([InlineKeyboardButton(text=conv["label"], callback_data=key)])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "Choose a conversion type:",
        reply_markup=build_start_keyboard(),
    )


@router.callback_query(F.data.in_(CONVERSIONS.keys()))
async def on_conversion_chosen(callback: CallbackQuery, state: FSMContext):
    conv = CONVERSIONS[callback.data]
    await state.set_state(ConversionState.waiting_for_file)
    await state.update_data(conversion=callback.data)
    await callback.message.answer(
        f"Selected: {conv['label']}\n"
        f"Now send me a <b>{conv['src']}</b> file as a document.",
        parse_mode="HTML",
    )
    await callback.answer()


@router.message(ConversionState.waiting_for_file, F.document)
async def on_file_received(message: Message, state: FSMContext):
    data = await state.get_data()
    conv_key = data.get("conversion")
    if not conv_key or conv_key not in CONVERSIONS:
        await message.answer("Something went wrong. Please /start again.")
        await state.clear()
        return

    conv = CONVERSIONS[conv_key]
    file_name = message.document.file_name or "file"
    file_ext = Path(file_name).suffix.lower()

    expected = conv["src"]
    accepted = {expected}
    if expected == ".jpeg":
        accepted.add(".jpg")

    if file_ext not in accepted:
        await message.answer(
            f"Wrong file type. Expected <b>{conv['src']}</b>, got <b>{file_ext}</b>.\n"
            f"Send the correct file or /start to pick another conversion.",
            parse_mode="HTML",
        )
        return

    status_msg = await message.answer("Converting...")

    src_path = None
    dst_path = None
    try:
        src_fd, src_path = tempfile.mkstemp(suffix=file_ext)
        os.close(src_fd)
        await bot.download(message.document, destination=src_path)

        stem = Path(file_name).stem
        dst_fd, dst_path = tempfile.mkstemp(suffix=conv["dst"])
        os.close(dst_fd)

        if conv["type"] == "image":
            convert_image(src_path, dst_path, conv["dst"])
        else:
            convert_audio(src_path, dst_path, conv["dst"])

        # Send result
        result_file = FSInputFile(dst_path, filename=f"{stem}{conv['dst']}")
        await message.answer_document(result_file)
        await status_msg.delete()
        await state.clear()

    except Exception as e:
        await status_msg.edit_text(f"Conversion failed: {e}")
        await state.clear()
    finally:
        for p in (src_path, dst_path):
            if p and os.path.exists(p):
                os.remove(p)


def convert_image(src: str, dst: str, dst_ext: str):
    img = Image.open(src)
    if dst_ext in (".jpeg", ".jpg") and img.mode in ("RGBA", "LA", "P"):
        img = img.convert("RGB")
    img.save(dst)


def convert_audio(src: str, dst: str, dst_ext: str):
    fmt = dst_ext.lstrip(".")
    audio = AudioSegment.from_file(src)
    audio.export(dst, format=fmt)


@router.message(ConversionState.waiting_for_file)
async def on_wrong_input(message: Message):
    await message.answer("Please send the file as a <b>document</b> (not as a photo).", parse_mode="HTML")


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
