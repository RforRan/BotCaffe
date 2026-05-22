from enum import Enum, auto
from engine import NLPEngine


# ─── Definisi State ───────────────────────────────────────────────────────────
class State(Enum):
    IDLE         = auto()
    ORDERING     = auto()
    CONFIRMATION = auto()
    PAYMENT      = auto()


# ─── Mesin Utama Chatbot ──────────────────────────────────────────────────────
class CoffeeFSM:

    def __init__(self):
        self.state    = State.IDLE
        self.nlp      = NLPEngine()
        self.cart     = []          # list of dict: {item, qty, price, emoji}
        self.response = ""

    # ─── Getter response ──────────────────────────────────────────────────────
    def get_response(self) -> str:
        return self.response

    # ─── Hitung total harga ───────────────────────────────────────────────────
    def calculate_total(self) -> int:
        return sum(item["price"] * item["qty"] for item in self.cart)

    # ─── Rangkai teks daftar menu ─────────────────────────────────────────────
    def get_menu_text(self) -> str:
        lines = ["**☕ Daftar Menu Logic Coffee:**\n"]
        for key, data in self.nlp.menu_data.items():
            lines.append(
                f"- {data['emoji']} **{key.capitalize()}**"
                f" (Rp {data['price']:,}): *{data['desc']}*"
            )
        lines.append("\nSilakan ketik pesanan Anda (contoh: *'Pesan 2 teh, 1 espresso'*).")
        return "\n".join(lines)

    # ─── Kurangi / hapus item dari keranjang ──────────────────────────────────
    def reduce_cart(self, item_to_reduce: str, qty_to_remove: int) -> str:
        """Kurangi qty item; hapus jika qty ≤ 0."""
        found = False
        message = ""
        for item in self.cart:
            if item["item"] == item_to_reduce:
                item["qty"] -= qty_to_remove
                found = True
                if item["qty"] <= 0:
                    self.cart.remove(item)
                    message = f"❌ **{item_to_reduce}** telah dihapus dari keranjang."
                else:
                    message = (
                        f"🔽 **{item_to_reduce}** dikurangi {qty_to_remove}. "
                        f"Sisa: {item['qty']}."
                    )
                break
        if not found:
            message = f"Gagal: **{item_to_reduce}** tidak ditemukan di keranjang Anda."
        return message

    # ─── Transisi utama FSM ───────────────────────────────────────────────────
    def step(self, user_input: str = ""):
        user_input = user_input.strip()
        intent     = self.nlp.detect_intent(user_input)

        # ── Global: reset sistem ──────────────────────────────────────────────
        if intent == "RESET_SYSTEM":
            self.__init__()
            self.response = "Sistem di-reset total. Halo! Mau pesan apa?"
            return

        # ── STATE: IDLE ───────────────────────────────────────────────────────
        if self.state == State.IDLE:
            self.state    = State.ORDERING
            self.response = (
                "Halo! Selamat datang di **Logic Coffee Shop** ☕\n"
                "Mau pesan apa hari ini? Ketik *'menu'* untuk melihat pilihan."
            )

        # ── STATE: ORDERING ───────────────────────────────────────────────────
        elif self.state == State.ORDERING:

            if intent == "ASK_MENU":
                self.response = self.get_menu_text()

            elif intent == "CANCEL_ALL":
                self.cart     = []
                self.response = "🗑️ Keranjang telah dikosongkan. Mau pesan yang lain?"

            elif intent == "REDUCE_ITEM":
                items_to_remove = self.nlp.parse_orders(user_input)
                if items_to_remove:
                    results = []
                    for itm in items_to_remove:
                        res = self.reduce_cart(itm["item"], itm["qty"])
                        results.append(res)
                    self.response = "\n".join(results)
                else:
                    self.response = (
                        "Item apa yang ingin dibatalkan? "
                        "Contoh: *'batalkan 1 kopi'*."
                    )

            elif intent == "CHECKOUT":
                if not self.cart:
                    self.response = "Keranjang masih kosong. Yuk pesan dulu!"
                else:
                    self.state    = State.CONFIRMATION
                    total         = self.calculate_total()
                    self.response = (
                        f"Total: **Rp {total:,}**\n"
                        "Lanjut bayar? *(Ya/Tidak)*"
                    )

            else:
                # Coba parse sebagai pesanan
                new_orders = self.nlp.parse_orders(user_input)
                if new_orders:
                    for order in new_orders:
                        existing = next(
                            (i for i in self.cart if i["item"] == order["item"]),
                            None,
                        )
                        if existing:
                            existing["qty"] += order["qty"]
                        else:
                            self.cart.append(order)
                    self.response = (
                        "✅ Pesanan ditambahkan. Ada lagi? "
                        "*(Ketik 'bayar' untuk selesai)*"
                    )
                else:
                    self.response = (
                        "Maaf, saya tidak mengerti. Coba: "
                        "*'pesan 2 kopi'* atau *'hapus 1 kopi'*."
                    )

        # ── STATE: CONFIRMATION ───────────────────────────────────────────────
        elif self.state == State.CONFIRMATION:
            intent = self.nlp.detect_intent(user_input)
            if intent == "YES":
                self.state = State.PAYMENT
                self.step()                  # auto-step ke PAYMENT
            elif intent == "NO":
                self.state    = State.ORDERING
                self.response = "Oke, silakan tambah atau ubah pesanan."
            else:
                self.response = "Jawab *'Ya'* atau *'Tidak'*."

        # ── STATE: PAYMENT ────────────────────────────────────────────────────
        elif self.state == State.PAYMENT:
            total         = self.calculate_total()
            self.response = (
                f"🎉 Terima kasih! Pembayaran **Rp {total:,}** diterima.\n"
                "Pesanan sedang diproses. Sampai jumpa! ☕"
            )
            self.cart  = []
            self.state = State.IDLE