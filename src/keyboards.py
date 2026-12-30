from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from data_menu import MENU_GOFOOD
from faq import FAQ_LENGKAP
from config import WA_ADMIN_LINK


def menu_utama_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("1. Menu & Rekomendasi", callback_data="menu_pesan")],
            [InlineKeyboardButton("2. Cek Stok", callback_data="menu_stok")],
            [InlineKeyboardButton("3. Hubungi Admin / Komplain", callback_data="menu_admin")],
            [InlineKeyboardButton("4. Bantuan / FAQ", callback_data="menu_faq")],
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
        label = f"{nama} - {harga}" + (" (Habis)" if status == "Habis" else "")
        tombol.append([InlineKeyboardButton(label, callback_data=f"item_{kode_kat}_{item_id}")])
    tombol.append([InlineKeyboardButton("Kembali", callback_data="menu_pesan")])
    return InlineKeyboardMarkup(tombol)


def detail_item_keyboard(kode_kat: str, item_id: str, status: str) -> InlineKeyboardMarkup:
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
    return InlineKeyboardMarkup(baris_tombol)


def faq_keyboard() -> InlineKeyboardMarkup:
    tombol = [
        [InlineKeyboardButton(judul, callback_data=f"faq_{kode}")]
        for kode, (judul, _) in FAQ_LENGKAP.items()
    ]
    tombol.append([InlineKeyboardButton("Kembali ke Menu Utama", callback_data="menu_utama")])
    return InlineKeyboardMarkup(tombol)


def back_faq_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("Kembali ke FAQ", callback_data="menu_faq")],
            [InlineKeyboardButton("Menu Utama", callback_data="menu_utama")],
        ]
    )


def back_utama_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [[InlineKeyboardButton("Kembali ke Menu Utama", callback_data="menu_utama")]]
    )


def admin_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("Chat WhatsApp Admin", url=WA_ADMIN_LINK)],
            [InlineKeyboardButton("Kembali ke Menu Utama", callback_data="menu_utama")],
        ]
    )