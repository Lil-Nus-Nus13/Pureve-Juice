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
(
    PILIH_GULA,
    PILIH_SUSU,
    PILIH_ES,
    INPUT_NAMA,
    INPUT_JUMLAH,
    INPUT_WA,
    INPUT_MAPS,
    KONFIRMASI,
    PILIH_BAYAR,
) = range(9)


def parse_harga(harga_str: str) -> int:
    return int(harga_str.replace("Rp", "").replace(".", "").strip())


def format_rupiah(nominal: int) -> str:
    return f"Rp{nominal:,}".replace(",", ".")


def opsi_keyboard(prefix: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton("Normal", callback_data=f"{prefix}_Normal"),
                InlineKeyboardButton("Less", callback_data=f"{prefix}_Less"),
                InlineKeyboardButton("No", callback_data=f"{prefix}_No"),
            ],
            [InlineKeyboardButton("Batal", callback_data="batal_pesan")],
        ]
    )


def konfirmasi_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("Sudah Benar, Lanjut Bayar", callback_data="lanjut_bayar")],
            [InlineKeyboardButton("Ulangi / Batal", callback_data="batal_pesan")],
        ]
    )


def pembayaran_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("QRIS", callback_data="bayar_QRIS")],
            [InlineKeyboardButton("Transfer Bank", callback_data="bayar_Transfer Bank")],
            [InlineKeyboardButton("COD (Bayar di Tempat)", callback_data="bayar_COD")],
            [InlineKeyboardButton("Batal", callback_data="batal_pesan")],
        ]
    )


async def mulai_pesan(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()

    # Kunci/hapus tombol di pesan foto menu agar tidak bisa diklik 2x
    try:
        await query.edit_message_reply_markup(reply_markup=None)
    except Exception:
        pass

    _, kode_kat, item_id = query.data.split("_", 2)
    kategori = MENU_GOFOOD.get(kode_kat)
    item = next((x for x in kategori["items"] if x[0] == item_id), None)

    context.user_data["pesanan"] = {
        "nama_jus": item[1],
        "harga_str": item[2],
        "harga": parse_harga(item[2]),
    }

    await query.message.reply_text(
        f"<b>{item[1]} ({item[2]})</b>\n\nPilih level <b>Gula</b>:",
        parse_mode="HTML",
        reply_markup=opsi_keyboard("gula"),
    )
    return PILIH_GULA


async def pilih_gula(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    if query.data == "batal_pesan":
        return await batal_dari_tombol(query, context)

    context.user_data["pesanan"]["gula"] = query.data.replace("gula_", "", 1)
    await query.edit_message_text(
        f"Gula: <b>{context.user_data['pesanan']['gula']}</b>\n\nPilih level <b>Susu</b>:",
        parse_mode="HTML",
        reply_markup=opsi_keyboard("susu"),
    )
    return PILIH_SUSU


async def pilih_susu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    if query.data == "batal_pesan":
        return await batal_dari_tombol(query, context)

    context.user_data["pesanan"]["susu"] = query.data.replace("susu_", "", 1)
    await query.edit_message_text(
        f"Gula: <b>{context.user_data['pesanan']['gula']}</b> | "
        f"Susu: <b>{context.user_data['pesanan']['susu']}</b>\n\n"
        "Pilih level <b>Es</b>:",
        parse_mode="HTML",
        reply_markup=opsi_keyboard("es"),
    )
    return PILIH_ES


async def pilih_es(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    if query.data == "batal_pesan":
        return await batal_dari_tombol(query, context)

    context.user_data["pesanan"]["es"] = query.data.replace("es_", "", 1)
    p = context.user_data["pesanan"]
    await query.edit_message_text(
        f"<b>{p['nama_jus']}</b> ({p['gula']} gula, {p['susu']} susu, {p['es']} es)\n\n"
        "Ketik <b>Nama</b> pemesan:\n"
        "<i>(Ketik /batal untuk membatalkan)</i>",
        parse_mode="HTML",
    )
    return INPUT_NAMA


async def input_nama(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["pesanan"]["nama_pemesan"] = update.message.text.strip()
    await update.message.reply_text(
        "Pesan <b>berapa gelas</b>? (angka saja, contoh: <code>2</code>)",
        parse_mode="HTML",
    )
    return INPUT_JUMLAH


async def input_jumlah(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    teks = update.message.text.strip()
    if not teks.isdigit() or int(teks) <= 0:
        await update.message.reply_text(
            "Masukkan angka lebih dari 0 ya. Contoh: <code>1</code> atau <code>2</code>",
            parse_mode="HTML",
        )
        return INPUT_JUMLAH

    context.user_data["pesanan"]["jumlah"] = int(teks)
    await update.message.reply_text(
        "Ketik <b>No WA</b> aktif:",
        parse_mode="HTML",
    )
    return INPUT_WA


async def input_wa(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["pesanan"]["no_wa"] = update.message.text.strip()
    await update.message.reply_text(
        "Kirim <b>Alamat / Link Maps</b> pengantaran:",
        parse_mode="HTML",
    )
    return INPUT_MAPS


async def input_maps(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    p = context.user_data["pesanan"]
    p["maps"] = update.message.text.strip()
    p["alamat"] = f"{p['maps']} (WA: {p['no_wa']})"
    p["catatan"] = f"Gula: {p['gula']}, Susu: {p['susu']}, Es: {p['es']}"
    total_str = format_rupiah(p["harga"] * p["jumlah"])

    ringkasan = (
        "<b>Konfirmasi Pesanan</b>\n\n"
        f"- Menu: <b>{p['nama_jus']}</b>\n"
        f"- Opsi: {p['catatan']}\n"
        f"- Jumlah: <b>{p['jumlah']}</b> ({total_str})\n"
        f"- Nama: {p['nama_pemesan']}\n"
        f"- No WA: {p['no_wa']}\n"
        f"- Maps: {p['maps']}\n\n"
        "Data sudah benar?"
    )
    await update.message.reply_text(
        ringkasan,
        parse_mode="HTML",
        reply_markup=konfirmasi_keyboard(),
    )
    return KONFIRMASI


async def konfirmasi(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    if query.data == "batal_pesan":
        return await batal_dari_tombol(query, context)

    await query.edit_message_text(
        "Pilih <b>Metode Pembayaran</b>:",
        parse_mode="HTML",
        reply_markup=pembayaran_keyboard(),
    )
    return PILIH_BAYAR


async def pilih_bayar(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()

    if query.data == "batal_pesan":
        return await batal_dari_tombol(query, context)

    metode = query.data.replace("bayar_", "", 1)
    p = context.user_data.get("pesanan", {})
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

    try:
        simpan_ke_excel(catatan)
    except PermissionError:
        await query.edit_message_text(
            "Gagal menyimpan karena file <b>pesanan.xlsx</b> sedang terbuka.\n"
            "Tutup file Excel lalu pilih ulang metode pembayaran.",
            parse_mode="HTML",
            reply_markup=pembayaran_keyboard(),
        )
        return PILIH_BAYAR

    context.user_data.pop("pesanan", None)

    with open(DATA_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    data.setdefault("pesanan", []).append(catatan)
    with open(DATA_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    ringkasan = (
        "<b>Pesanan Berhasil Dicatat</b>\n\n"
        f"- Menu: <b>{p['nama_jus']}</b>\n"
        f"- Opsi: {p.get('catatan', '-')}\n"
        f"- Jumlah: <b>{p['jumlah']}</b> ({total_str})\n"
        f"- Nama: {p['nama_pemesan']}\n"
        f"- No WA: {p['no_wa']}\n"
        f"- Maps: {p['maps']}\n"
        f"- Pembayaran: <b>{metode}</b>\n\n"
        "Terima kasih! Pesanan kamu siap diproses."
    )

    tombol = InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("Menu Utama", callback_data="menu_utama")],
            [InlineKeyboardButton("Keluar", callback_data="menu_keluar")],
        ]
    )

    await query.edit_message_text(ringkasan, parse_mode="HTML", reply_markup=tombol)
    return ConversationHandler.END


async def batal_dari_tombol(query, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data.pop("pesanan", None)
    await query.edit_message_text(
        "Pesanan dibatalkan. Ketik <code>/start</code> untuk kembali ke menu.",
        parse_mode="HTML",
    )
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
            PILIH_GULA: [CallbackQueryHandler(pilih_gula, pattern=r"^(gula_|batal_pesan)")],
            PILIH_SUSU: [CallbackQueryHandler(pilih_susu, pattern=r"^(susu_|batal_pesan)")],
            PILIH_ES: [CallbackQueryHandler(pilih_es, pattern=r"^(es_|batal_pesan)")],
            INPUT_NAMA: [MessageHandler(filters.TEXT & ~filters.COMMAND, input_nama)],
            INPUT_JUMLAH: [MessageHandler(filters.TEXT & ~filters.COMMAND, input_jumlah)],
            INPUT_WA: [MessageHandler(filters.TEXT & ~filters.COMMAND, input_wa)],
            INPUT_MAPS: [MessageHandler(filters.TEXT & ~filters.COMMAND, input_maps)],
            KONFIRMASI: [CallbackQueryHandler(konfirmasi, pattern=r"^(lanjut_bayar|batal_pesan)")],
            PILIH_BAYAR: [CallbackQueryHandler(pilih_bayar, pattern=r"^(bayar_|batal_pesan)")],
        },
        fallbacks=[CommandHandler("batal", batal_pesan)],
    )