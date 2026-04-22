import streamlit as st
import pandas as pd
from io import BytesIO

# 1. Konfigurasi Halaman
st.set_page_config(page_title="Simulasi Kredit", layout="centered")

# 2. Judul Aplikasi
st.title("🏦 Simulasi Kredit Bank")
st.write("Aplikasi perhitungan kredit praktis untuk Tablet.")

# 3. Input Data (Dibuat lebih sederhana agar tidak error)
st.subheader("📌 Data Input")
col1, col2 = st.columns(2)

with col1:
    gaji_bersih = st.number_input("Gaji Bersih (Rp)", value=10000000, step=500000)
    cicilan_lain = st.number_input("Cicilan Bank Lain (Rp)", value=0, step=100000)
    plafond = st.number_input("Plafond Pinjaman (Rp)", value=150000000, step=1000000)

with col2:
    jangka_waktu = st.number_input("Jangka Waktu (Bulan)", value=36, step=1)
    bunga_tahunan = st.number_input("Suku Bunga Tahunan (%)", value=10.5, step=0.1)
    rate_asuransi = st.number_input("Rate Asuransi (Contoh: 0.0050)", value=0.0050, format="%.4f")

# 4. Logika Perhitungan
biaya_admin = 950000 if plafond >= 150000000 else 850000
biaya_provisi = 0.01 * plafond
biaya_asuransi = plafond * rate_asuransi
total_biaya = biaya_admin + biaya_provisi + biaya_asuransi
kredit_diterima = plafond - total_biaya

# Rumus Anuitas
bunga_bulanan = (bunga_tahunan / 100) / 12
if bunga_bulanan > 0:
    angsuran = (plafond * bunga_bulanan) / (1 - (1 + bunga_bulanan)**-jangka_waktu)
else:
    angsuran = plafond / jangka_waktu

# Installment Ratio
total_kewajiban = angsuran + cicilan_lain
ir_persen = (total_kewajiban / gaji_bersih) * 100

# 5. Tampilan Hasil
st.divider()
st.subheader("📊 Hasil Perhitungan")

# Menampilkan angka utama dengan kotak berwarna
st.info(f"**Kredit Diterima Bersih: Rp {kredit_diterima:,.0f}**")
st.warning(f"**Angsuran Per Bulan: Rp {angsuran:,.0f}**")

# Tabel Rincian
st.write("Rincian Biaya:")
df_biaya = pd.DataFrame({
    "Deskripsi": ["Provisi (1%)", "Administrasi", "Asuransi"],
    "Jumlah": [f"Rp {biaya_provisi:,.0f}", f"Rp {biaya_admin:,.0f}", f"Rp {biaya_asuransi:,.0f}"]
})
st.table(df_biaya)

# Status IR
status_ir = "✅ AMAN" if ir_persen <= 40 else "⚠️ TERLALU TINGGI"
st.write(f"**Installment Ratio (IR): {ir_persen:.2f}% ({status_ir})**")

# 6. Tombol Download Excel
df_export = pd.DataFrame({
    "Parameter": ["Plafond", "Tenor", "Kredit Diterima", "Angsuran", "IR"],
    "Nilai": [plafond, jangka_waktu, kredit_diterima, angsuran, f"{ir_persen:.2f}%"]
})

output = BytesIO()
with pd.ExcelWriter(output, engine='openpyxl') as writer:
    df_export.to_excel(writer, index=False)

st.download_button(
    label="💾 DOWNLOAD EXCEL",
    data=output.getvalue(),
    file_name="Simulasi_Kredit.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
)
