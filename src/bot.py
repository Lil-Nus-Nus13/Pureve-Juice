import json
import os
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")

DATA_PATH = os.path.join(os.path.dirname(__file__), "data_menu.json")


def load_data():
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    pesan = (
        "Halo! Selamat datang di *Pureve Juice Bot*.\n\n"
        "Perintah yang tersedia:\n"
        "• /stok — Cek ketersediaan varian jus\n"
        "• /faq <kata> — Contoh: `/faq stevia`, `/faq tunggu`, `/faq order`\n"
        "• /komplain — Kirim keluhan atau kendala pesanan"
    )
    await update.message.reply_text(pesan, parse_mode="Markdown")


async def stok(update: Update, context: ContextTypes.DEFAULT_TYPE):
    data = load_data()["menu"]
    baris = ["*Stok Pureve Juice Hari Ini:*"]
    for item in data.values():
        status = f"{item['stok']} botol" if item["stok"] > 0 else "Habis"
        baris.append(f"• {item['nama']} (Rp{item['harga']:,}) — {status}")
    await update.message.reply_text("\n".join(baris), parse_mode="Markdown")


async def faq(update: Update, context: ContextTypes.DEFAULT_TYPE):
    data_faq = load_data()["faq"]
    if not context.args:
        daftar = ", ".join(data_faq.keys())
        await update.message.reply_text(
            f"Gunakan: `/faq <topik>`\nTopik tersedia: {daftar}",
            parse_mode="Markdown",
        )
        return

    topik = context.args[0].lower()
    jawaban = data_faq.get(
        topik, "Topik tidak ditemukan. Coba: stevia, tunggu, atau order."
    )
    await update.message.reply_text(jawaban)


async def komplain(update: Update, context: ContextTypes.DEFAULT_TYPE):
    pesan = (
        "Mohon maaf atas ketidaknyamanannya. "
        "Silakan sampaikan kendala Anda dengan format:\n"
        "Nama - Tanggal Order - Detail Keluhan\n"
        "Tim Pureve Juice akan segera menindaklanjuti."
    )
    await update.message.reply_text(pesan)


def main():
    if not TOKEN:
        raise ValueError("BOT_TOKEN belum diset di file .env!")

    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("stok", stok))
    app.add_handler(CommandHandler("faq", faq))
    app.add_handler(CommandHandler("komplain", komplain))

    print("Bot Pureve Juice sedang berjalan...")
    app.run_polling()


if __name__ == "__main__":
    main()
