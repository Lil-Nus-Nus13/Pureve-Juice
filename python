import json
import os
from pathlib import Path
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")
DATA_PATH = Path(__file__).parent / "data_menu.json"


def load_data() -> dict:
    with DATA_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    teks = (
        "Halo! Ini prototipe Telegram Bot *Pureve Juice* (simulasi PKL).\n"
        "Perintah tersedia:\n"
        "/faq stevia | /faq jam_tunggu | /faq order\n"
        "/stok — cek status stok simulasi\n"
        "/komplain <pesan> — eskalasi ke admin"
    )
    await update.message.reply_text(teks, parse_mode="Markdown")


async def faq(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    data = load_data()["faq"]
    key = (context.args[0].lower() if context.args else "").strip()
    if key in data:
        await update.message.reply_text(data[key])
    else:
        pilihan = ", ".join(data.keys())
        await update.message.reply_text(f"Pilih topik FAQ: {pilihan}")


async def stok(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    items = load_data()["stok"].values()
    baris = [
        f"- {item['nama']}: {'Ready' if item['ready'] else 'Habis'} (stok: {item['sisa']})"
        for item in items
    ]
    await update.message.reply_text("Status stok (simulasi):\n" + "\n".join(baris))


async def komplain(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    pesan = " ".join(context.args).strip()
    if not pesan:
        await update.message.reply_text("Gunakan: /komplain <detail kendala pesanan>")
        return
    await update.message.reply_text(
        "Komplain dicatat untuk eskalasi ke admin/manajemen (tidak diproses otomatis oleh bot)."
    )


def main() -> None:
    if not TOKEN:
        raise RuntimeError("BOT_TOKEN belum diatur di .env")
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("faq", faq))
    app.add_handler(CommandHandler("stok", stok))
    app.add_handler(CommandHandler("komplain", komplain))
    app.run_polling()


if __name__ == "__main__":
    main()
