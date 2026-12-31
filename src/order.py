import json
from datetime import datetime
from pathlib import Path
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    ConversationHandler,
    MessageHandler,
    filters,
)

from data_menu import MENU_GOFOOD
from excel_helper import simpan_ke_excel

DATA_PATH = Path(__file__).resolve().parent / "data.json"
INPUT_NAMA, INPUT_JUMLAH, INPUT_ALAMAT, INPUT_CATATAN, PILIH_BAYAR = range(5)


def parse_harga(harga_str: str) -> int:
    return int(harga_str.replace("Rp", "").replace(".", "").strip())


def format_rupiah(nominal: int) -> str:
    return f"Rp{nominal:,}".replace(",", ".")


def pembayaran_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("QRIS", callback_data="bayar_QRIS")],
            [InlineKeyboardButton("Transfer Bank", callback_data="bayar_Transfer Bank")],
            [InlineKeyboardButton("COD (Bayar di Tempat)", callback_data="bayar_COD")],
            [InlineKeyboardButton("Batalkan Pesanan", callback_data="batal_pesan")],
        ]
    )


async def mulai_pesan(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    _, kode_kat, item_id = query.data.split("_", 2)
    kategori = MENU_GOFOOD.get(kode_kat)
    item = next((x for x in kategori["items"] if x[0] == item_id), None)

    context.user_data["pesanan"] = {
        "nama_jus": item[1],
        "harga_str": item[2],
        "harga": parse_harga(item[2]),
    }

    await query.message.reply_text(
        f"Kamu memilih: <b>{item[1]} ({item[2]})</b>\n\n"
        "Silakan ketik <b>Nama</b> pemesan:\n"
        "<i>(Ketik /batal untuk membatalkan)</i>",
        parse_mode="HTML",
    )
    return INPUT_NAMA


async def input_nama(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["pesanan"]["nama_pemesan"] = update.message.text.strip()
    await update.message.reply_text(
        "Mau pesan <b>berapa gelas</b>? (Masukkan angka, contoh: <code>2</code>)",
        parse_mode="HTML",
    )
    return INPUT_JUMLAH


async def input_jumlah(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    teks = update.message.text.strip()
    if not teks.isdigit() or int(teks) <= 0:
        await update.message.reply_text(
            "Jumlah harus berupa angka lebih dari 0. Contoh: <code>1</code> atau <code>2</code>",
            parse_mode="HTML",
        )
        return INPUT_JUMLAH

    context.user_data["pesanan"]["jumlah"] = int(teks)
    await update.message.reply_text(
        "Masukkan <b>Alamat Pengiriman</b> lengkap:",
        parse_mode="HTML",
    )
    return INPUT_ALAMAT


async def input_alamat(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["pesanan"]["alamat"] = update.message.text.strip()
    await update.message.reply_text(
        "Ada <b>catatan / permintaan tambahan</b>?\n"
        "<i>(Contoh: less sugar, pakai stevia, tanpa es, dll. Ketik <code>-</code> jika tidak ada)</i>",
        parse_mode="HTML",
    )
    return INPUT_CATATAN


async def input_catatan(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    teks = update.message.text.strip()
    context.user_data["pesanan"]["catatan"] = "-" if not teks else teks
    await update.message.reply_text(
        "Pilih <b>Metode Pembayaran</b>:",
        parse_mode="HTML",
        reply_markup=pembayaran_keyboard(),
    )
    return PILIH_BAYAR


async def pilih_bayar(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()

    if query.data == "batal_pesan":
        context.user_data.pop("pesanan", None)
        await query.edit_message_text(
            "Pesanan dibatalkan. Ketik <code>/start</code> untuk kembali ke menu.",
            parse_mode="HTML",
        )
        return ConversationHandler.END

    metode = query.data.replace("bayar_", "", 1)
    p = context.user_data.pop("pesanan", {})
    total_str = format_rupiah(p["harga"] * p["jumlah"])

    catatan = {
        "waktu": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "nama_pemesan": p["nama_pemesan"],
        "nama_jus": p["nama_jus"],
        "jumlah": p["jumlah"],
        "harga_str": p["harga_str"],
        "total_str": total_str,
        "alamat": p["alamat"],
        "catatan": p.get("catatan", "-"),
        "metode": metode,
        "status": "Menunggu Konfirmasi",
    }

    simpan_ke_excel(catatan)

    with open(DATA_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    data.setdefault("pesanan", []).append(catatan)
    with open(DATA_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    ringkasan = (
        "<b>Pesanan Berhasil Dicatat</b>\n\n"
        f"- Menu: <b>{p['nama_jus']}</b>\n"
        f"- Jumlah: <b>{p['jumlah']}</b> ({p['harga_str']}/pcs)\n"
        f"- Total: <b>{total_str}</b>\n"
        f"- Nama: {p['nama_pemesan']}\n"
        f"- Alamat: {p['alamat']}\n"
        f"- Catatan: {p.get('catatan', '-')}\n"
        f"- Pembayaran: <b>{metode}</b>\n\n"
        "Data pesanan sudah tersimpan di Excel dan siap diproses."
    )

    tombol = InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("Menu Utama", callback_data="menu_utama")],
            [InlineKeyboardButton("Keluar", callback_data="menu_keluar")],
        ]
    )

    await query.edit_message_text(ringkasan, parse_mode="HTML", reply_markup=tombol)
    return ConversationHandler.END


async def batal_pesan(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data.pop("pesanan", None)
    await update.message.reply_text(
        "Pesanan dibatalkan. Ketik <code>/start</code> untuk mulai lagi.",
        parse_mode="HTML",
    )
    return ConversationHandler.END


def get_order_handler() -> ConversationHandler:
    return ConversationHandler(
        entry_points=[CallbackQueryHandler(mulai_pesan, pattern=r"^pesan_")],
        states={
            INPUT_NAMA: [MessageHandler(filters.TEXT & ~filters.COMMAND, input_nama)],
            INPUT_JUMLAH: [MessageHandler(filters.TEXT & ~filters.COMMAND, input_jumlah)],
            INPUT_ALAMAT: [MessageHandler(filters.TEXT & ~filters.COMMAND, input_alamat)],
            INPUT_CATATAN: [MessageHandler(filters.TEXT & ~filters.COMMAND, input_catatan)],
            PILIH_BAYAR: [CallbackQueryHandler(pilih_bayar, pattern=r"^(bayar_|batal_pesan)")],
        },
        fallbacks=[CommandHandler("batal", batal_pesan)],
    )