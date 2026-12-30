import json
from datetime import datetime
from telegram import Update
from telegram.ext import ContextTypes
from config import ADMIN_IDS, DATA_PATH


def load_data() -> dict:
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def save_data(data: dict) -> None:
    with open(DATA_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


async def lapor_stok(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id
    if ADMIN_IDS and user_id not in ADMIN_IDS:
        await update.message.reply_text("Akses ditolak (Khusus Admin).")
        return
    if len(context.args) < 2:
        await update.message.reply_text("Gunakan: /lapor_stok <outlet> <item dan kondisi>")
        return

    outlet = context.args[0]
    item = " ".join(context.args[1:])
    data = load_data()
    data.setdefault("laporan_stok", []).append(
        {
            "waktu": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "admin_id": user_id,
            "outlet": outlet,
            "item": item,
        }
    )
    save_data(data)
    await update.message.reply_text(
        f"Laporan stok berhasil disimpan:\nOutlet: {outlet}\nItem: {item}"
    )