import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
SRC_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_IDS = [
    int(x.strip())
    for x in os.getenv("ADMIN_ID", "").split(",")
    if x.strip().isdigit()
]

WA_ADMIN_LINK = "https://wa.me/6281234567890"
DATA_PATH = SRC_DIR / "data.json"
EXCEL_PATH = SRC_DIR / "pesanan.xlsx"
IMAGES_DIR = SRC_DIR / "images"