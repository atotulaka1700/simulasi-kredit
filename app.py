import streamlit as st
import pandas as pd
from io import BytesIO

# 1. Konfigurasi Tampilan untuk Tablet & Mobile
st.set_page_config(
    page_title="Simulasi Kredit Modern",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Custom CSS agar tampilan lebih profesional di Tablet
st.markdown("""
    <style>
    .main { background-color: #f0f2f6; }
    .stNumberInput input { font-size: 18px !important; }
    .stButton>button { 
        width: 100%; 
        height: 3.5em; 
        font-size: 20px !important; 
        font-weight: bold;
        background-color: #007bff;
        color: white;
        border-radius: 12px;
    }
    .status-card {
        background-color: white;
        padding: 20px;
        border-radius: 15px;
        box-shadow: 0 4px 10px rgba(0,0,0,0.1);
        margin-bottom: 20px;
    }
    </style>
    """, unsafe_allow_stdio=True)

st.title("🏦 Simulasi Kredit Bank")
st.write("Gunakan aplikasi ini untuk menghitung estimasi kredit nasabah.")

# 2. Input Data Nasabah
st.markdown('<div class="status-card">', unsafe_allow_stdio=True)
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
st.markdown('</div>', unsafe_allow_stdio=True)

# 3. Logika Perhitungan (Sesuai Permintaan Anda)
# Biaya Administrasi: >= 150jt = 950rb, < 150jt = 850rb
biaya_admin = 950000 if plafond >= 150000000 else 850000

# Biaya Provisi: 1% dari Plafond
biaya_provisi = 0.01 * plafond

# Biaya Asuransi: Plafond * Rate
biaya_asuransi = plafond * rate_asuransi

total_biaya = biaya_admin + biaya_provisi + biaya_asuransi
kredit_diterima = plafond - total_biaya

# Hitung Angsuran Per Bulan (Anuitas)
bunga_bulanan = (bunga_tahunan / 100) / 12
angsuran = (plafond * bunga_bulanan) / (1 - (1 + bunga_bulanan)**-jangka_waktu)

# Hitung Installment Ratio (IR)
total_kewajiban = angsuran + cicilan_lain
ir_persen = (total_kewajiban / gaji_bersih) * 100

# 4. Tampilan Hasil Simulasi
st.subheader("📊 Hasil Perhitungan")
st.markdown('<div class="status-card">', unsafe_allow_stdio=True)

c1, c2 = st.columns(2)
c1.metric("Angsuran/Bulan", f"Rp {angsuran:,.0f}")
c2.metric("Kredit Diterima (Bersih)", f"Rp {kredit_diterima:,.0f}")

st.divider()

# Rincian Potongan
st.write("**Rincian Potongan Biaya:**")
data_biaya = {
    "Deskripsi": ["Biaya Provisi (1%)", "Biaya Administrasi", "Biaya Asuransi", "TOTAL POTONGAN"],
    "Jumlah": [biaya_provisi, biaya_admin, biaya_asuransi, total_biaya]
}
df_biaya = pd.DataFrame(data_biaya)
st.table(df_biaya.style.format({"Jumlah": "Rp {:,.0f}"}))

# Status IR
color = "red" if ir_persen > 40 else "green" # Batas aman IR biasanya 40%
st.markdown(f"**Installment Ratio (IR):** <span style='color:{color}; font-size:24px; font-weight:bold;'>{ir_persen:.2f}%</span>", unsafe_allow_stdio=True)
st.markdown('</div>', unsafe_allow_stdio=True)

# 5. Fitur Simpan Ke Excel
# Menyiapkan data untuk diekspor
df_export = pd.DataFrame({
    "Parameter": [
        "Gaji Bersih", "Cicilan Bank Lain", "Plafond Pinjaman", "Jangka Waktu", 
        "Bunga Tahunan", "Biaya Provisi", "Biaya Administrasi", "Biaya Asuransi", 
        "Kredit Diterima Bersih", "Angsuran Per Bulan", "Installment Ratio (IR)"
    ],
    "Nilai": [
        gaji_bersih, cicilan_lain, plafond, jangka_waktu, 
        f"{bunga_tahunan}%", biaya_provisi, biaya_admin, biaya_asuransi, 
        kredit_diterima, angsuran, f"{ir_persen:.2f}%"
    ]
})

output = BytesIO()
with pd.ExcelWriter(output, engine='openpyxl') as writer:
    df_export.to_excel(writer, index=False, sheet_name='Simulasi_Kredit')

st.download_button(
    label="💾 SIMPAN KE EXCEL & CETAK",
    data=output.getvalue(),
    file_name="Simulasi_Kredit_Nasabah.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
)