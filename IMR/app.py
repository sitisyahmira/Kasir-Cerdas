import streamlit as st
import pandas as pd
from datetime import date
import uuid

# ===============================
# KONFIGURASI HALAMAN
# ===============================
st.set_page_config(
    page_title="Kasir Cerdas",
    page_icon="💰",
    layout="wide"
)

# ===============================
# SESSION STATE
# ===============================
if "transaksi" not in st.session_state:
    st.session_state.transaksi = []

# ===============================
# SIDEBAR
# ===============================
st.sidebar.title("💰 Kasir Cerdas")
menu = st.sidebar.radio(
    "Menu",
    [
        "📊 Dashboard",
        "💵 Input Transaksi",
        "🔮 Prediksi & Rekomendasi"
    ]
)

# ===============================
# HEADER
# ===============================
st.title("💰 Aplikasi Kasir Cerdas")
st.caption("Kasir • Prediksi Penjualan • Rekomendasi Usaha")

# ======================================================
# 1. DASHBOARD
# ======================================================
if menu == "📊 Dashboard":
    st.subheader("📊 Ringkasan KPI")

    if st.session_state.transaksi:
        df = pd.DataFrame(st.session_state.transaksi)

        col1, col2, col3 = st.columns(3)
        col1.metric("Total Transaksi", len(df))
        col2.metric("Total Penjualan", f"Rp {df['total'].sum():,.0f}")
        col3.metric("Rata-rata Transaksi", f"Rp {df['total'].mean():,.0f}")

        st.subheader("Riwayat Transaksi")
        st.dataframe(df, use_container_width=True)
    else:
        st.info("Belum ada transaksi")

# ======================================================
# 2. INPUT TRANSAKSI
# ======================================================
elif menu == "💵 Input Transaksi":
    st.subheader("🧾 Input Transaksi Kasir")

    with st.form("form_transaksi"):
        tanggal = st.date_input("Tanggal", date.today())
        nama_produk = st.text_input("Nama Produk")
        harga = st.number_input("Harga Jual (Rp)", min_value=0)
        jumlah = st.number_input("Jumlah", min_value=1)
        metode = st.selectbox(
            "Metode Pembayaran",
            ["Cash", "QRIS", "E-Wallet", "Transfer"]
        )
        submit = st.form_submit_button("Simpan Transaksi")

    if submit:
        total = harga * jumlah
        st.session_state.transaksi.append({
            "id": str(uuid.uuid4())[:8],
            "tanggal": tanggal,
            "produk": nama_produk,
            "harga": harga,
            "jumlah": jumlah,
            "metode": metode,
            "total": total
        })
        st.success(f"✅ Transaksi berhasil | Total Rp {total:,.0f}")

# ======================================================
# 3. PREDIKSI & REKOMENDASI
# ======================================================
elif menu == "🔮 Prediksi & Rekomendasi":
    st.subheader("🔮 Prediksi Penjualan & Rekomendasi Usaha")

    if not st.session_state.transaksi:
        st.warning("Belum ada data transaksi")
    else:
        df = pd.DataFrame(st.session_state.transaksi)

        # ===============================
        # PREDIKSI (Rata-rata sederhana)
        # ===============================
        rata_penjualan = df["total"].mean()
        prediksi_bulan_depan = rata_penjualan * 30

        st.metric(
            "Prediksi Penjualan Bulan Depan",
            f"Rp {prediksi_bulan_depan:,.0f}"
        )

        # ===============================
        # ANALISIS PRODUK
        # ===============================
        produk_laris = (
            df.groupby("produk")["jumlah"]
            .sum()
            .sort_values(ascending=False)
        )

        st.subheader("📈 Produk Terlaris")
        st.dataframe(produk_laris.reset_index(), use_container_width=True)

        # ===============================
        # REKOMENDASI USAHA
        # ===============================
        st.subheader("💡 Rekomendasi Usaha")

        rekomendasi = []

        if prediksi_bulan_depan > 1000000:
            rekomendasi.append("📦 Tingkatkan stok karena penjualan diprediksi meningkat.")

        if produk_laris.iloc[0] >= 10:
            rekomendasi.append(
                f"🔥 Produk '{produk_laris.index[0]}' sangat laku, disarankan dipromosikan."
            )

        if df["metode"].value_counts().idxmax() != "Cash":
            rekomendasi.append("💳 Fokuskan metode pembayaran non-tunai untuk kemudahan pelanggan.")

        if not rekomendasi:
            rekomendasi.append("⚠️ Penjualan masih rendah, pertimbangkan promo atau diskon.")

        for r in rekomendasi:
            st.success(r)
