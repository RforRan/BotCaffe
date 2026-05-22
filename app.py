import streamlit as st
from FSM import CoffeeFSM

# ─── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Logic Coffee Bot",
    page_icon="☕",
    layout="wide",
)

# ─── Custom CSS ───────────────────────────────────────────────────────────────
st.markdown(
    """
    <style>
        .stMetric {
            background-color: #f0f2f6;
            padding: 15px;
            border-radius: 10px;
            border: 1px solid #e0e0e0;
        }
        .stChatMessage { padding: 10px; }
        .cart-item {
            background: #f8f9fa;
            border-radius: 8px;
            padding: 8px 12px;
            margin-bottom: 6px;
            border-left: 3px solid #6c63ff;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# ─── Inisialisasi session ─────────────────────────────────────────────────────
if "bot" not in st.session_state:
    st.session_state.bot = CoffeeFSM()
    st.session_state.bot.step()          # sapaan awal
    st.session_state.history = [
        {"role": "assistant", "content": st.session_state.bot.get_response()}
    ]

# ─── Header ───────────────────────────────────────────────────────────────────
st.title("☕ Logic Coffee Shop")
st.markdown("---")

# ─── Layout: 2 Tab ────────────────────────────────────────────────────────────
tab1, tab2 = st.tabs(["💬 Chat Pemesanan", "📋 Daftar Menu"])

# ════════════════════════════════════════════════════════════════════════════════
# TAB 1 — CHATBOT
# ════════════════════════════════════════════════════════════════════════════════
with tab1:
    col_chat, col_info = st.columns([2, 1])

    # ── Kolom kanan: keranjang & info ─────────────────────────────────────────
    with col_info:
        st.subheader("🛒 Keranjang")

        if st.session_state.bot.cart:
            total = 0
            for i, item in enumerate(st.session_state.bot.cart):
                subtotal = item["price"] * item["qty"]
                total   += subtotal
                st.markdown(
                    f"**{i+1}. {item['emoji']} {item['item'].capitalize()}**",
                )
                st.caption(
                    f"{item['qty']} x Rp {item['price']:,} = Rp {subtotal:,}"
                )

            st.divider()
            st.metric("Total Tagihan", f"Rp {total:,}")

            if st.button("🗑️ Kosongkan Keranjang"):
                st.session_state.bot.cart = []
                st.rerun()
        else:
            st.info("Keranjang masih kosong.")

        st.markdown("---")
        st.caption(f"Status Bot: `{st.session_state.bot.state.name}`")

        if st.button("🔄 Reset Sistem"):
            st.session_state.clear()
            st.rerun()

    # ── Kolom kiri: area chat ─────────────────────────────────────────────────
    with col_chat:
        # Container chat dengan scroll
        chat_container = st.container(height=500)

        with chat_container:
            for msg in st.session_state.history:
                with st.chat_message(msg["role"]):
                    st.markdown(msg["content"])

        # Input user
        if prompt := st.chat_input("Contoh: Pesan 2 kopi dan 1 teh..."):
            # 1. Simpan pesan user ke history
            st.session_state.history.append({"role": "user", "content": prompt})

            # 2. Proses di FSM
            st.session_state.bot.step(prompt)
            bot_reply = st.session_state.bot.get_response()

            # 3. Simpan balasan bot
            st.session_state.history.append(
                {"role": "assistant", "content": bot_reply}
            )

            # 4. Rerun agar UI terupdate
            st.rerun()

# ════════════════════════════════════════════════════════════════════════════════
# TAB 2 — DAFTAR MENU
# ════════════════════════════════════════════════════════════════════════════════
with tab2:
    st.header("Daftar Menu Kami")
    st.markdown("*Minuman terbaik diracik dengan **logika** dan **cinta**.*")
    st.markdown("---")

    # Ambil data menu dari NLP engine
    menu_items = st.session_state.bot.nlp.menu_data

    # Grid 2 kolom
    cols = st.columns(2)
    for index, (key, data) in enumerate(menu_items.items()):
        with cols[index % 2]:
            with st.container():
                st.markdown(f"### {data['emoji']} {key.capitalize()}")
                st.markdown(f"*{data['desc']}*")
                st.metric(label="Harga", value=f"Rp {data['price']:,}")
                st.markdown("---")