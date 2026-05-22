import re


class NLPEngine:
    def __init__(self):
        # Database menu dengan info lengkap
        self.menu_data = {
            "kopi":     {"price": 15000, "emoji": "☕", "desc": "Kopi hitam klasik"},
            "latte":    {"price": 20000, "emoji": "🥛", "desc": "Espresso dengan susu steamed"},
            "teh":      {"price": 10000, "emoji": "🍵", "desc": "Teh melati hangat"},
            "espresso": {"price": 18000, "emoji": "⚡", "desc": "Shot kopi murni pekat"},
        }

        # Regex untuk angka
        self.re_number = r"\b(\d+)\b"

        # Regex dinamis dari keys menu
        menu_keys = "|".join(self.menu_data.keys())
        self.re_menu = rf"\b({menu_keys})\b"

        # Regex pemisah kalimat (koma, titik, 'dan', '&')
        self.re_split = r"[,.]|\bdan\b|\b&\b"

        # Regex untuk pembatalan / pengurangan
        self.re_cancel_all = r"\b(batalkan semua|hapus semua|reset keranjang|kosongkan)\b"
        self.re_reduce    = r"\b(batalkan|kurangi|tidak jadi|hapus|cancel)\b"

    # ─── Helper: proses satu segmen kalimat ───────────────────────────────────
    def _parse_single_segment(self, text: str):
        """Memproses potongan kalimat, misal: '2 teh' atau 'espresso 3'"""
        text = text.lower().strip()

        # 1. Cari item menu
        item_match = re.search(self.re_menu, text)
        if not item_match:
            return None

        item_key = item_match.group(1)

        # 2. Cari jumlah (default 1)
        qty_match = re.search(self.re_number, text)
        qty = int(qty_match.group(1)) if qty_match else 1

        return {
            "item":  item_key,
            "qty":   qty,
            "price": self.menu_data[item_key]["price"],
            "emoji": self.menu_data[item_key]["emoji"],
        }

    # ─── Parse seluruh kalimat pesanan ────────────────────────────────────────
    def parse_orders(self, full_text: str):
        """Memecah kalimat majemuk menjadi list order.
        Contoh: 'pesan teh 2, espresso 2' → [{'item':'teh','qty':2,...}, ...]
        """
        segments = re.split(self.re_split, full_text)
        found_orders = []
        for segment in segments:
            if segment.strip():
                order = self._parse_single_segment(segment)
                if order:
                    found_orders.append(order)
        return found_orders

    # ─── Deteksi intent pengguna ───────────────────────────────────────────────
    def detect_intent(self, text: str) -> str:
        text = text.lower()

        if re.search(r"\b(reset|ulang|batal semua)\b", text):
            return "RESET_SYSTEM"
        if re.search(self.re_cancel_all, text):
            return "CANCEL_ALL"
        if re.search(self.re_reduce, text):
            return "REDUCE_ITEM"
        if re.search(r"(menu|daftar|apa saja|jual apa|list)", text):
            return "ASK_MENU"
        if re.search(r"\b(selesai|bayar|checkout|cukup)\b", text):
            return "CHECKOUT"
        if re.search(r"\b(ya|yes|oke|betul|siap|baik)\b", text):
            return "YES"
        if re.search(r"\b(tidak|enggak|batal|no|salah)\b", text):
            return "NO"
        return "UNKNOWN"

    # ─── Tampilkan menu (opsional / debugging) ────────────────────────────────
    def print_menu(self):
        print(self.menu_data)