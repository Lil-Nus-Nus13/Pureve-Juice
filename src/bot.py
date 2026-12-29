import json
import os
from pathlib import Path
from dotenv import load_dotenv
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    ConversationHandler,
    MessageHandler,
    filters,
)

# Load .env dari folder root project
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")
DATA_PATH = Path(__file__).resolve().parent / "data.json"
IMAGES_DIR = Path(__file__).resolve().parent / "images"

# State untuk ConversationHandler pemesanan
INPUT_NAMA, INPUT_JUMLAH, INPUT_ALAMAT, PILIH_BAYAR = range(4)

# Format tiap item: (id_unik, nama, harga, status, nama_file_gambar, deskripsi)
MENU_GOFOOD = {
    "single": {
        "judul": "SINGLE",
        "items": [
            ("alpukat", "Jus Alpukat", "Rp20.000", "Ready", "jus_alpukat.jpg", "Jus alpukat segar dengan tekstur creamy dan rasa yang lembut."),
            ("apel", "Jus Apel", "Rp19.000", "Ready", "jus_apel.jpg", "Jus apel segar dengan rasa manis alami, kaya vitamin, dan menyegarkan."),
            ("buahnaga", "Jus Buah Naga", "Rp19.000", "Ready", "jus_buah_naga.jpg", "Jus buah naga dengan warna merah alami, kaya serat, dan manis menyegarkan."),
            ("jambu", "Jus Jambu Biji", "Rp17.000", "Ready", "jus_jambu_biji.jpg", "Jus jambu yang kental, manis khas, dan kaya vitamin C untuk daya tahan tubuh."),
            ("lemon", "Jus Lemon Import", "Rp19.000", "Ready", "jus_lemon_import.jpg", "Jus lemon dengan rasa asam menyegarkan, penuh vitamin C, cocok untuk detoks tubuh."),
            ("mangga", "Jus Mangga", "Rp15.500", "Ready", "jus_mangga.jpg", "Harga khusus dari Rp19.000. Jus mangga creamy dan segar dengan rasa manis asam."),
            ("nanas", "Jus Nanas", "Rp18.000", "Ready", "jus_nanas.jpg", "Jus nanas alami dengan cita rasa manis segar dan sedikit asam."),
            ("pisang", "Jus Pisang", "Rp17.000", "Ready", "jus_pisang.jpg", "Jus pisang lembut dengan rasa manis alami, kaya kalium dan nutrisi."),
            ("sirsak", "Jus Sirsak", "Rp17.000", "Ready", "jus_sirsak.jpg", "Jus sirsak yang mengandung vitamin C serta senyawa alami."),
            ("strawberry", "Jus Strawberry", "Rp19.000", "Ready", "jus_strawberry.jpg", "Jus strawberry segar alami dengan rasa manis asam, kaya antioksidan."),
            ("sunkist", "Jus Sunkist", "Rp19.000", "Ready", "jus_sunkist.jpg", "Jus sunkist dengan rasa asam manis yang menyegarkan, kaya vitamin C."),
            ("wortel", "Jus Wortel", "Rp16.000", "Ready", "jus_wortel.jpg", "Jus wortel manis alami, kaya vitamin A dan beta-karoten."),
            ("kurma", "Jus Kurma", "Rp17.000", "Habis", "jus_kurma.jpg", "Jus kurma dengan rasa manis alami bermanfaat untuk menambah energi."),
        ],
    },
    "mix": {
        "judul": "MIX (2 Buah)",
        "items": [
            ("apple_berry", "Apple Berry", "Rp22.000", "Ready", "apple_berry.jpg", "Perpaduan apel dan strawberry dengan rasa manis asam yang menyegarkan."),
            ("apple_breeze", "Apple Breeze", "Rp21.000", "Ready", "apple_breeze.jpg", "Perpaduan apel dan lemon memberikan sensasi menyegarkan."),
            ("apple_glow", "Apple Glow", "Rp20.000", "Ready", "apple_glow.jpg", "Perpaduan apel dan wortel, kaya vitamin A, C, dan serat."),
            ("apple_splash", "Apple Splash", "Rp21.000", "Ready", "apple_splash.jpg", "Perpaduan apel dan nanas dalam sekali tegukan yang menyegarkan."),
            ("berry_banana", "Berry Banana", "Rp21.000", "Ready", "berry_banana.jpg", "Perpaduan strawberry dan pisang yang asam, manis, dan segar."),
            ("berry_breeze", "Berry Breeze", "Rp21.000", "Ready", "berry_breeze.jpg", "Perpaduan strawberry dan lemon dengan rasa asam manis khas."),
            ("berry_snow", "Berry Snow", "Rp21.000", "Ready", "berry_snow.jpg", "Perpaduan strawberry dan sirsak yang segar, kaya antioksidan."),
            ("berry_splash", "Berry Splash", "Rp21.000", "Ready", "berry_splash.jpg", "Jus campuran strawberry nanas dengan rasa manis asam khas."),
            ("carrot_breeze", "Carrot Breeze", "Rp19.000", "Ready", "carrot_breeze.jpg", "Perpaduan wortel dan lemon dengan rasa segar dan sedikit asam."),
            ("guava_breeze", "Guava Breeze", "Rp19.000", "Ready", "guava_breeze.jpg", "Perpaduan jambu dan lemon yang kaya vitamin dan menyegarkan."),
            ("mango_berry", "Mango Berry", "Rp22.000", "Ready", "mango_berry.jpg", "Perpaduan mangga dan strawberry dengan rasa manis sedikit asam."),
            ("purple_banana", "Purple Banana", "Rp19.000", "Ready", "purple_banana.jpg", "Harga khusus dari Rp21.000. Perpaduan buah naga dan pisang manis lembut."),
            ("purple_berry", "Purple Berry", "Rp22.000", "Ready", "purple_berry.jpg", "Perpaduan buah naga dan strawberry segar untuk kesehatan kulit."),
            ("purple_breeze", "Purple Breeze", "Rp21.000", "Ready", "purple_breeze.jpg", "Perpaduan buah naga dan lemon segar untuk revitalisasi tubuh."),
        ],
    },
    "fusion": {
        "judul": "FUSION (3 Buah)",
        "items": [
            ("berry_fusion", "Berry Fusion", "Rp23.000", "Ready", "berry_fusion.jpg", "Perpaduan strawberry, mangga, dan sirsak."),
            ("purple_fusion", "Purple Fusion", "Rp23.000", "Ready", "purple_fusion.jpg", "Perpaduan buah naga, mangga, dan nanas."),
            ("sunberry_fusion", "Sunberry Fusion", "Rp23.000", "Ready", "sunberry_fusion.jpg", "Perpaduan apel, strawberry, dan nanas."),
            ("tropical_fusion", "Tropical Fusion", "Rp22.000", "Ready", "tropical_fusion.jpg", "Perpaduan wortel, strawberry, dan nanas."),
        ],
    },
    "smoothie": {
        "judul": "SMOOTHIE",
        "items": [
            ("avocado_smoothie", "Avocado Smoothie", "Rp26.000", "Ready", "avocado_smoothie.jpg", "Perpaduan alpukat, yogurt, milk base, dan oat."),
            ("banana_smoothie", "Banana Smoothie", "Rp23.000", "Ready", "banana_smoothie.jpg", "Perpaduan pisang, yogurt, milk base, dan oat."),
            ("mango_smoothie", "Mango Smoothie", "Rp21.000", "Ready", "mango_smoothie.jpg", "Harga khusus dari Rp24.000. Perpaduan mangga, yogurt, milk base, dan oat."),
            ("strawberry_smoothie", "Strawberry Smoothie", "Rp26.000", "Ready", "strawberry_smoothie.jpg", "Perpaduan strawberry, yogurt, milk base, dan oat."),
            ("sunkist_smoothie", "Sunkist Smoothie", "Rp26.000", "Ready", "sunkist_smoothie.jpg", "Perpaduan sunkist, yogurt, milk base, dan oat."),
            ("date_smoothie", "Date Smoothie", "Rp23.000", "Habis", "date_smoothie.jpg", "Perpaduan kurma, yogurt, milk base, dan oat."),
        ],
    },
    "veggie": {
        "judul": "VEGGIE",
        "items": [
            ("apple_veggie", "Apple Veggie", "Rp21.000", "Ready", "apple_veggie.jpg", "Kombinasi apel, pokcoy, timun, dan oat."),
            ("avocado_veggie", "Avocado Veggie", "Rp21.000", "Ready", "avocado_veggie.jpg", "Kombinasi alpukat, pokcoy, timun, dan oat."),
            ("banana_veggie", "Banana Veggie", "Rp19.000", "Ready", "banana_veggie.jpg", "Kombinasi pisang, pokcoy, timun, dan oat."),
            ("lemon_veggie", "Lemon Veggie", "Rp21.000", "Ready", "lemon_veggie.jpg", "Kombinasi lemon, pokcoy, timun, dan oat."),
            ("mango_veggie", "Mango Veggie", "Rp21.000", "Ready", "mango_veggie.jpg", "Kombinasi mangga, pokcoy, timun, dan oat."),
            ("pineapple_veggie", "Pineapple Veggie", "Rp20.000", "Ready", "pineapple_veggie.jpg", "Kombinasi nanas, pokcoy, timun, dan oat."),
            ("purple_veggie", "Purple Veggie", "Rp21.000", "Ready", "purple_veggie.jpg", "Kombinasi buah naga, pokcoy, timun, dan oat."),
            ("sunkist_veggie", "Sunkist Veggie", "Rp21.000", "Ready", "sunkist_veggie.jpg", "Kombinasi sunkist, pokcoy, timun, dan oat."),
        ],
    },
}

FAQ_LENGKAP = {
    "favorit": (
        "Menu Favorit",
        "Yang paling sering dipesan: Jus Mangga (Rp15.500), Avocado Smoothie (Rp26.000), "
        "Mango Smoothie (Rp21.000), dan Purple Banana (Rp19.000)."
    ),
    "murah": (
        "Menu Paling Murah",
        "Paling hemat saat ini:\n"
        "- Jus Mangga: Rp15.500 (harga promo dari Rp19.000)\n"
        "- Jus Wortel: Rp16.000\n"
        "- Jus Jambu Biji, Pisang, Sirsak: Rp17.000"
    ),
    "stevia": (
        "Pakai Gula atau Stevia?",
        "Tersedia opsi pemanis alami daun stevia yang lebih rendah kalori, "
        "atau bisa request tanpa gula / normal sugar sesuai selera."
    ),
    "custom": (
        "Bisa Request Es / Manis?",
        "Bisa. Saat pemesanan silakan tulis catatan seperti less sugar, no sugar, "
        "less ice, atau tanpa es."
    ),
    "jam": (
        "Jam Buka & Waktu Tunggu",
        "Estimasi pembuatan sekitar 5-10 menit tergantung antrean. "
        "Untuk ketersediaan stok harian bisa langsung cek menu Cek Stok."
    ),
    "ongkir": (
        "Cara Order & Pengiriman",
        "Bisa pesan langsung lewat tombol Pesan Jus di bot ini (simulasi) "
        "atau melalui GoFood pada outlet Pureve Juice Kaliurang UII."
    ),
    "sehat": (
        "Cocok untuk Diet?",
        "Cocok. Kamu bisa pilih kategori VEGGIE (campuran sayur, buah, dan oat) "
        "atau request pemanis daun stevia tanpa tambahan gula pasir."
    ),
    "bayar": (
        "Metode Pembayaran",
        "Menerima pembayaran via QRIS, Transfer Bank, dan COD (Bayar di Tempat)."
    ),
}


def load_data() -> dict:
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def parse_harga(harga_str: str) -> int:
    return int(harga_str.replace("Rp", "").replace(".", "").strip())


def format_rupiah(nominal: int) -> str:
    return f"Rp{nominal:,}".replace(",", ".")


def menu_utama_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("Pesan Jus", callback_data="menu_pesan")],
            [InlineKeyboardButton("Cek Stok", callback_data="menu_stok")],
            [InlineKeyboardButton("Bantuan / FAQ", callback_data="menu_faq")],
            [InlineKeyboardButton("Tentang Pureve", callback_data="menu_tentang")],
            [InlineKeyboardButton("Keluar", callback_data="menu_keluar")],
        ]
    )


def kategori_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("SINGLE", callback_data="kat_single")],
            [InlineKeyboardButton("MIX (2 Buah)", callback_data="kat_mix")],
            [InlineKeyboardButton("FUSION (3 Buah)", callback_data="kat_fusion")],
            [InlineKeyboardButton("SMOOTHIE", callback_data="kat_smoothie")],
            [InlineKeyboardButton("VEGGIE", callback_data="kat_veggie")],
            [InlineKeyboardButton("Kembali ke Menu Utama", callback_data="menu_utama")],
        ]
    )


def items_keyboard(kode_kat: str) -> InlineKeyboardMarkup:
    tombol = []
    for item_id, nama, harga, status, _, _ in MENU_GOFOOD[kode_kat]["items"]:
        label = f"{nama} - {harga}"
        if status == "Habis":
            label += " (Habis)"
        tombol.append(
            [InlineKeyboardButton(label, callback_data=f"item_{kode_kat}_{item_id}")]
        )
    tombol.append([InlineKeyboardButton("Kembali", callback_data="menu_pesan")])
    return InlineKeyboardMarkup(tombol)


def pembayaran_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("QRIS", callback_data="bayar_QRIS")],
            [InlineKeyboardButton("Transfer Bank", callback_data="bayar_Transfer Bank")],
            [InlineKeyboardButton("COD (Bayar di Tempat)", callback_data="bayar_COD")],
            [InlineKeyboardButton("Batalkan Pesanan", callback_data="batal_pesan")],
        ]
    )


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    teks = (
        "<b>Selamat datang di Pureve Juice Bot!</b>\n\n"
        "Jus segar, smoothie, dan veggie mix dengan opsi pemanis alami daun stevia.\n"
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
            await query.message.delete()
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
            await query.message.delete()
        else:
            await query.edit_message_text(teks, parse_mode="HTML")

    elif query.data == "menu_pesan":
        teks = (
            "<b>Pilih Kategori Jus</b>\n\n"
            "Silakan pilih jenis minuman yang kamu inginkan:"
        )
        tombol = kategori_keyboard()
        if query.message.photo:
            await query.message.reply_text(teks, parse_mode="HTML", reply_markup=tombol)
            await query.message.delete()
        else:
            await query.edit_message_text(teks, parse_mode="HTML", reply_markup=tombol)

    elif query.data.startswith("kat_"):
        kode_kat = query.data.replace("kat_", "", 1)
        kategori = MENU_GOFOOD.get(kode_kat)
        if not kategori:
            return

        teks = (
            f"<b>{kategori['judul']}</b>\n\n"
            "Silakan pilih jus untuk melihat foto & detailnya:"
        )
        tombol = items_keyboard(kode_kat)
        if query.message.photo:
            await query.message.reply_text(teks, parse_mode="HTML", reply_markup=tombol)
            await query.message.delete()
        else:
            await query.edit_message_text(teks, parse_mode="HTML", reply_markup=tombol)

    elif query.data.startswith("item_"):
        _, kode_kat, item_id = query.data.split("_", 2)
        kategori = MENU_GOFOOD.get(kode_kat)
        if not kategori:
            return

        item = next((x for x in kategori["items"] if x[0] == item_id), None)
        if not item:
            return

        _, nama, harga, status, file_gambar, deskripsi = item
        status_teks = "Tersedia" if status == "Ready" else "Habis"
        caption = (
            f"<b>{nama}</b>\n"
            f"Kategori: {kategori['judul']}\n"
            f"Harga: <b>{harga}</b>\n"
            f"Status: {status_teks}\n\n"
            f"{deskripsi}"
        )

        baris_tombol = []
        if status == "Ready":
            baris_tombol.append(
                [InlineKeyboardButton("Pesan Jus Ini", callback_data=f"pesan_{kode_kat}_{item_id}")]
            )
        baris_tombol.append(
            [InlineKeyboardButton("Kembali ke Daftar Jus", callback_data=f"kat_{kode_kat}")]
        )
        baris_tombol.append(
            [InlineKeyboardButton("Menu Utama", callback_data="menu_utama")]
        )
        tombol = InlineKeyboardMarkup(baris_tombol)

        folder_kat = IMAGES_DIR / kode_kat.upper()
        path_gambar = folder_kat / file_gambar
        if not path_gambar.exists():
            path_gambar = folder_kat / file_gambar.replace(".jpg", ".webp")

        if path_gambar.exists():
            with open(path_gambar, "rb") as foto:
                await query.message.reply_photo(
                    photo=foto,
                    caption=caption,
                    parse_mode="HTML",
                    reply_markup=tombol,
                )
            await query.message.delete()
        else:
            await query.edit_message_text(
                caption + f"\n\n<i>(Foto belum tersedia di src/images/{kode_kat.upper()}/)</i>",
                parse_mode="HTML",
                reply_markup=tombol,
            )

    elif query.data == "menu_stok":
        items = data.get("stok", {}).values()
        baris = [
            f"- {item['nama']}: <b>{item['status']}</b> (stok: {item['jumlah']})"
            for item in items
        ]
        teks = "<b>Status Stok (Simulasi)</b>\n\n" + "\n".join(baris)
        tombol = InlineKeyboardMarkup(
            [[InlineKeyboardButton("Kembali ke Menu Utama", callback_data="menu_utama")]]
        )
        await query.edit_message_text(teks, parse_mode="HTML", reply_markup=tombol)

    elif query.data == "menu_faq":
        tombol_faq = [
            [InlineKeyboardButton(judul, callback_data=f"faq_{kode}")]
            for kode, (judul, _) in FAQ_LENGKAP.items()
        ]
        tombol_faq.append(
            [InlineKeyboardButton("Kembali ke Menu Utama", callback_data="menu_utama")]
        )
        await query.edit_message_text(
            "<b>Bantuan / FAQ</b>\n\nPilih pertanyaan yang sering ditanyakan:",
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup(tombol_faq),
        )

    elif query.data.startswith("faq_"):
        topik = query.data.replace("faq_", "", 1)
        if topik in FAQ_LENGKAP:
            judul, jawaban = FAQ_LENGKAP[topik]
            teks = f"<b>{judul}</b>\n\n{jawaban}"
        else:
            jawaban = data.get("faq", {}).get(topik, "Topik FAQ belum tersedia.")
            teks = f"<b>FAQ: {topik}</b>\n\n{jawaban}"

        back_faq = InlineKeyboardMarkup(
            [
                [InlineKeyboardButton("Kembali ke FAQ", callback_data="menu_faq")],
                [InlineKeyboardButton("Menu Utama", callback_data="menu_utama")],
            ]
        )
        await query.edit_message_text(teks, parse_mode="HTML", reply_markup=back_faq)

    elif query.data == "menu_tentang":
        teks = (
            "<b>Tentang Pureve Juice</b>\n\n"
            "Prototipe Telegram Bot <b>Pureve Juice, Jus Premium, Kaliurang UII</b> (simulasi PKL).\n"
            "Menyediakan kategori Single, Mix (2 Buah), Fusion (3 Buah), Smoothie, dan Veggie."
        )
        tombol = InlineKeyboardMarkup(
            [[InlineKeyboardButton("Kembali ke Menu Utama", callback_data="menu_utama")]]
        )
        await query.edit_message_text(teks, parse_mode="HTML", reply_markup=tombol)


# --- Alur Pemesanan (ConversationHandler) ---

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
    total = p["harga"] * p["jumlah"]

    ringkasan = (
        "<b>Pesanan Berhasil Dicatat (Simulasi)</b>\n\n"
        f"- Menu: <b>{p['nama_jus']}</b>\n"
        f"- Jumlah: <b>{p['jumlah']}</b> ({p['harga_str']}/pcs)\n"
        f"- Total: <b>{format_rupiah(total)}</b>\n"
        f"- Nama: {p['nama_pemesan']}\n"
        f"- Alamat: {p['alamat']}\n"
        f"- Pembayaran: <b>{metode}</b>\n\n"
        "Terima kasih sudah memesan di Pureve Juice."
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


async def stok(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    items = load_data().get("stok", {}).values()
    baris = [
        f"- {item['nama']}: {item['status']} (stok: {item['jumlah']})"
        for item in items
    ]
    await update.message.reply_text("Status stok (simulasi):\n" + "\n".join(baris))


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
    jawaban = data.get(topik, f"Topik '{topik}' tidak ditemukan.")
    await update.message.reply_text(jawaban)


async def komplain(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.args:
        await update.message.reply_text("Gunakan: /komplain <detail kendala pesanan>")
        return
    pesan = " ".join(context.args)
    await update.message.reply_text(
        f"Komplain kamu sudah dicatat (simulasi):\n\"{pesan}\"\nTim kami akan segera menindaklanjuti."
    )


def main() -> None:
    token = os.getenv("BOT_TOKEN")
    if not token:
        raise RuntimeError("BOT_TOKEN belum diatur di .env")

    app = Application.builder().token(token).build()

    conv_pesan = ConversationHandler(
        entry_points=[CallbackQueryHandler(mulai_pesan, pattern=r"^pesan_")],
        states={
            INPUT_NAMA: [MessageHandler(filters.TEXT & ~filters.COMMAND, input_nama)],
            INPUT_JUMLAH: [MessageHandler(filters.TEXT & ~filters.COMMAND, input_jumlah)],
            INPUT_ALAMAT: [MessageHandler(filters.TEXT & ~filters.COMMAND, input_alamat)],
            PILIH_BAYAR: [CallbackQueryHandler(pilih_bayar, pattern=r"^(bayar_|batal_pesan)")],
        },
        fallbacks=[CommandHandler("batal", batal_pesan)],
    )

    app.add_handler(conv_pesan)
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("stok", stok))
    app.add_handler(CommandHandler("faq", faq))
    app.add_handler(CommandHandler("komplain", komplain))
    app.add_handler(CallbackQueryHandler(button_handler))

    print("Bot Pureve Juice aktif...")
    app.run_polling()


if __name__ == "__main__":
    main()