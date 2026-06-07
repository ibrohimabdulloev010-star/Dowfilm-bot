import os, re, requests, asyncio
from concurrent.futures import ThreadPoolExecutor
import yt_dlp
from pyrogram import Client, filters
from pyrogram.types import Message

API_ID    = int(os.environ.get("API_ID", "37934080"))
API_HASH  = os.environ.get("API_HASH", "9120b8999f1f7d1bc725c41a36ecf8e6")
BOT_TOKEN = os.environ.get("BOT_TOKEN", "8912936988:AAEo9Zs1YEN9FGHkN8g-WNEc3LhtmbDuMz8")

DOWNLOAD_DIR = os.path.expanduser("~/downloads")
os.makedirs(DOWNLOAD_DIR, exist_ok=True)
executor = ThreadPoolExecutor(max_workers=4)
app = Client("dowfilm", api_id=API_ID, api_hash=API_HASH, bot_token=BOT_TOKEN)

def ytdlp_download(url):
    ydl_opts = {
        'outtmpl': f'{DOWNLOAD_DIR}/%(title)s.%(ext)s',
        'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]',
        'merge_output_format': 'mp4',
        'noplaylist': True,
        'quiet': True,
        'concurrent_fragment_downloads': 8,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        filepath = ydl.prepare_filename(info)
    fixed = filepath.replace(".mp4", "_fixed.mp4")
    os.system(f'ffmpeg -i "{filepath}" -c copy -movflags faststart "{fixed}" -y -loglevel quiet')
    if os.path.exists(filepath):
        os.remove(filepath)
    return fixed

async def show_progress(current, total, msg):
    pct = current * 100 / total
    bar = "█" * int(pct // 10) + "░" * (10 - int(pct // 10))
    try:
        await msg.edit(f"📤 Ирсол мешавад...\n{bar} {pct:.0f}%\n{current/1024/1024:.1f} / {total/1024/1024:.1f} MB")
    except:
        pass

def extract_url(message):
    if message.text:
        text = message.text.strip()
        if text.startswith("http"):
            return text
    if message.web_page:
        return message.web_page.url
    if message.entities:
        for e in message.entities:
            if e.type.value == "url":
                return message.text[e.offset:e.offset+e.length]
    return None

@app.on_message(filters.command("start"))
async def start(client, message: Message):
    await message.reply("🎬 Dowfilm Bot\n\nЛинки филмро фиристед!\n\n✅ YouTube\n✅ TikTok\n✅ Facebook\n✅ 1000+ сайт\n⚡ Суръатнок!")

@app.on_message(filters.text)
async def handle(client, message: Message):
    if message.text and message.text.startswith("/"):
        return
    url = extract_url(message)
    if not url:
        return
    msg = await message.reply("⏳ Донлуд шуруъ шуд... ⚡")
    loop = asyncio.get_event_loop()
    try:
        await msg.edit("📥 Донлуд мешавад...")
        filepath = await loop.run_in_executor(executor, ytdlp_download, url)
        if not filepath or not os.path.exists(filepath):
            await msg.edit("❌ Донлуд нашуд!")
            return
        size_mb = os.path.getsize(filepath) / 1024 / 1024
        await msg.edit(f"✅ {size_mb:.0f}MB — Ирсол мешавад...")
        await message.reply_video(filepath, caption=f"🎬 {os.path.basename(filepath)}\n📦 {size_mb:.1f}MB", supports_streaming=True, progress=show_progress, progress_args=(msg,))
        os.remove(filepath)
        await msg.delete()
    except Exception as e:
        await msg.edit(f"❌ Хато:\n`{str(e)}`")

print("✅ Dowfilm Bot кор мекунад!")
app.run()
