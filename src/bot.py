from datetime import datetime
from telegram import Update
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from admin import lapor_stok, load_data
from config import BOT_TOKEN, IMAGES_DIR
from data_menu import MENU_GOFOOD
from excel_helper import simpan_komplain
from faq import FAQ_LENGKAP
from keyboards import (
    admin_keyboard,
    back_faq_keyboard,
    back_utama_keyboard,
    detail_item_keyboard,
    faq_keyboard,
    items_keyboard,
    kategori_keyboard,
    menu_utama_keyboard,
)
from order import get_order_handler


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    teks = (
        "<b>Selamat datang di Pureve Juice Bot!</b>\n\n"
        "Jus segar, smoothie, dan veggie mix dengan opsi pemanis alami daun stevia.\n\n"
        "<b>Jam Operasional:</b>\n"
        "- Outlet 1-3: 24 Jam\n"
        "- Outlet 4: 08:00 - 22:00\n\n"
        "Silakan pilih menu di bawah ini:"
    )

    if update.message:
        await update.message.reply_text(
            teks, parse_mode="HTML", reply_markup=menu_utama_keyboard()
        )
    elif update.callback_query:
        query = update.callback_query
        if query.message.photo:
            await query.message.reply_text(
                teks, parse_mode="HTML", reply_markup=menu_utama_keyboard()
            )
            try:
                await query.message.delete()
            except Exception:
                pass
        else:
            await query.edit_message_text(
                teks, parse_mode="HTML", reply_markup=menu_utama_keyboard()
            )


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    data = load_data()

    if query.data == "menu_utama":
        await start(update, context)

    elif query.data == "menu_keluar":
        teks = (
            "Terima kasih sudah berkunjung ke <b>Pureve Juice Bot</b>.\n\n"
            "Kalau mau mulai lagi, silakan ketik <code>/start</code>."
        )
        if query.message.photo:
            await query.message.reply_text(teks, parse_mode="HTML")
            try:
                await query.message.delete()
            except Exception:
                pass
        else:
            await query.edit_message_text(teks, parse_mode="HTML")

    elif query.data == "menu_pesan":
        path_brosur = IMAGES_DIR / "menu_lengkap.png"
        teks = (
            "<b>Daftar Menu Pureve Juice</b>\n\n"
            "Silakan pilih kategori di bawah untuk mulai memesan:"
        )

        if path_brosur.exists():
            with open(path_brosur, "rb") as foto:
                await query.message.reply_photo(
                    photo=foto,
                    caption=teks,
                    parse_mode="HTML",
                    reply_markup=kategori_keyboard(),
                )
            try:
                await query.message.delete()
            except Exception:
                pass
        else:
            if query.message.photo:
                await query.message.reply_text(
                    teks, parse_mode="HTML", reply_markup=kategori_keyboard()
                )
                try:
                    await query.message.delete()
                except Exception:
                    pass
            else:
                await query.edit_message_text(
                    teks, parse_mode="HTML", reply_markup=kategori_keyboard()
                )

    elif query.data == "menu_admin":
        teks = (
            "<b>Hubungi Admin / Komplain</b>\n\n"
            "Jika ada kendala pesanan atau pertanyaan khusus, silakan hubungi admin kami "
            "melalui WhatsApp atau ketik:\n"
            "<code>/komplain detail kendala kamu</code>"
        )
        await query.edit_message_text(
            teks, parse_mode="HTML", reply_markup=admin_keyboard()
        )

    elif query.data.startswith("kat_"):
        kode_kat = query.data.replace("kat_", "", 1)
        kategori = MENU_GOFOOD.get(kode_kat)
        if not kategori:
            return

        # Kunci tombol kategori supaya klik ke-2 tidak mengirim daftar menu dobel
        try:
            await query.edit_message_reply_markup(reply_markup=None)
        except Exception:
            pass

        teks = f"<b>{kategori['judul']}</b>\n\nSilakan pilih jus untuk melihat foto & detailnya:"
        if query.message.photo:
            await query.message.reply_text(
                teks, parse_mode="HTML", reply_markup=items_keyboard(kode_kat)
            )
            try:
                await query.message.delete()
            except Exception:
                pass
        else:
            await query.edit_message_text(
                teks, parse_mode="HTML", reply_markup=items_keyboard(kode_kat)
            )

    elif query.data.startswith("item_"):
        _, kode_kat, item_id = query.data.split("_", 2)
        kategori = MENU_GOFOOD.get(kode_kat)
        item = next((x for x in kategori["items"] if x[0] == item_id), None) if kategori else None
        if not item:
            return

        # Kunci tombol item supaya klik cepat tidak mengirim foto jus dobel
        try:
            await query.edit_message_reply_markup(reply_markup=None)
        except Exception:
            pass

        _, nama, harga, status, file_gambar, deskripsi = item
        status_teks = "Tersedia" if status == "Ready" else "Habis"
        caption = (
            f"<b>{nama}</b>\n"
            f"Kategori: {kategori['judul']}\n"
            f"Harga: <b>{harga}</b>\n"
            f"Status: {status_teks}\n\n"
            f"{deskripsi}"
        )
        tombol = detail_item_keyboard(kode_kat, item_id, status)

        folder_kat = IMAGES_DIR / kode_kat.upper()
        path_gambar = folder_kat / file_gambar
        if not path_gambar.exists():
            path_gambar = folder_kat / file_gambar.replace(".jpg", ".webp")

        if path_gambar.exists():
            with open(path_gambar, "rb") as foto:
                await query.message.reply_photo(
                    photo=foto, caption=caption, parse_mode="HTML", reply_markup=tombol
                )
            try:
                await query.message.delete()
            except Exception:
                pass
        else:
            await query.edit_message_text(
                caption + f"\n\n<i>(Foto belum tersedia di src/images/{kode_kat.upper()}/)</i>",
                parse_mode="HTML",
                reply_markup=tombol,
            )

    elif query.data == "menu_stok":
        teks = (
            "<b>Status Stok Menu Pureve Juice</b>\n\n"
            "Semua menu <b>tersedia</b> hari ini!\n"
            "Silakan langsung pilih menu favoritmu untuk memesan."
        )
        await query.edit_message_text(
            teks, parse_mode="HTML", reply_markup=back_utama_keyboard()
        )

    elif query.data == "menu_faq":
        await query.edit_message_text(
            "<b>Bantuan / FAQ</b>\n\nPilih pertanyaan yang sering ditanyakan:",
            parse_mode="HTML",
            reply_markup=faq_keyboard(),
        )

    elif query.data.startswith("faq_"):
        topik = query.data.replace("faq_", "", 1)
        if topik in FAQ_LENGKAP:
            judul, jawaban = FAQ_LENGKAP[topik]
            teks = f"<b>{judul}</b>\n\n{jawaban}"
        else:
            jawaban = data.get("faq", {}).get(topik, "Topik FAQ belum tersedia.")
            teks = f"<b>FAQ: {topik}</b>\n\n{jawaban}"
        await query.edit_message_text(
            teks, parse_mode="HTML", reply_markup=back_faq_keyboard()
        )


async def stok(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Status Stok Menu Pureve Juice:\n\nSemua menu tersedia hari ini! Silakan langsung memesan."
    )


async def faq(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    data = load_data().get("faq", {})
    if not context.args:
        daftar = ", ".join(list(FAQ_LENGKAP.keys()) + list(data.keys()))
        await update.message.reply_text(f"Pilih topik FAQ: {daftar}")
        return

    topik = context.args[0].lower()
    if topik in FAQ_LENGKAP:
        judul, jawaban = FAQ_LENGKAP[topik]
        await update.message.reply_text(f"{judul}\n\n{jawaban}")
        return

    await update.message.reply_text(data.get(topik, f"Topik '{topik}' tidak ditemukan."))


async def komplain(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.args:
        await update.message.reply_text("Gunakan: /komplain <detail kendala pesanan>")
        return

    pesan = " ".join(context.args)
    waktu = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    user_id = update.effective_user.id
    nama = update.effective_user.first_name

    simpan_komplain(waktu, user_id, nama, pesan)

    await update.message.reply_text(
        f'Komplain kamu sudah dicatat:\n"{pesan}"\nTim kami akan segera menindaklanjuti.'
    )


def main() -> None:
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN belum diatur di .env")

    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(get_order_handler())
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("stok", stok))
    app.add_handler(CommandHandler("lapor_stok", lapor_stok))
    app.add_handler(CommandHandler("faq", faq))
    app.add_handler(CommandHandler("komplain", komplain))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, start))

    print("Bot Pureve Juice aktif...")
    app.run_polling()


if __name__ == "__main__":
    main()