import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter   # <<< IMPORT PENTING

# ====================================================================
#  STREAMLIT - FULL FORM (SINGLE COLUMN)
#  Mengikuti rumus REFERENSI 100% identik
# ====================================================================

st.set_page_config(page_title="EV Projection Model", layout="centered")

st.title("📈 EV Projection Model (Reference-Based Calculation)")
st.write("Semua perhitungan mengikuti rumus referensi secara **identik 100%**.")

# ================================================================
# FORM INPUT
# ================================================================

with st.form("ev_form"):

    st.subheader("Baseline Kendaraan (Tahun 2024) — sesuai referensi")
    mobil_2024 = st.number_input("Jumlah Mobil 2024", value=5280009)
    motor_2024 = st.number_input("Jumlah Motor 2024", value=4530647)

    st.subheader("Growth Tahunan (Referensi: 4%)")
    growth = st.number_input("Growth rate (misalnya 0.04 = 4%)", value=0.04, step=0.01)

    st.subheader("Proporsi Privat & Rental (Referensi: 0.8/0.2 dan 0.9/0.1)")
    prop_mobil_privat = st.slider("Proporsi Mobil Privat", 0.0, 1.0, 0.8)
    prop_motor_privat = st.slider("Proporsi Motor Privat", 0.0, 1.0, 0.9)

    prop_mobil_rental = st.slider("Proporsi Mobil Rental", 0.0, 1.0, 0.2)
    prop_motor_rental = st.slider("Proporsi Motor Rental", 0.0, 1.0, 0.1)

    st.subheader("Probabilitas Model SP (sesuai referensi)")
    st.write("Masukkan probabilitas untuk tiap skenario")

    # === DEFAULT PROBABILITAS SESUAI REFERENSI ===
    P_M_do = st.number_input("Mobil — Do Nothing", value=0.25)
    P_M_mod = st.number_input("Mobil — Moderat", value=0.45)
    P_M_opt = st.number_input("Mobil — Optimistis", value=0.70)

    P_W_do = st.number_input("Motor — Do Nothing", value=0.13)
    P_W_mod = st.number_input("Motor — Moderat", value=0.49)
    P_W_opt = st.number_input("Motor — Optimistis", value=0.94)

    st.subheader("Parameter Energi — mengikuti referensi")
    km_mobil = st.number_input("Jarak tempuh mobil per tahun (km)", value=12000)
    km_motor = st.number_input("Jarak tempuh motor per tahun (km)", value=10000)

    kwh_mobil = st.number_input("Konsumsi energi EV mobil (kWh/km)", value=0.18)
    kwh_motor = st.number_input("Konsumsi energi EV motor (kWh/km)", value=0.04)

    st.subheader("Proporsi Jenis EV (Referensi: 0.35 mobil / 0.65 motor)")
    prop_mobil = st.number_input("Proporsi EV mobil", value=0.35)
    prop_motor = st.number_input("Proporsi EV motor", value=0.65)

    st.subheader("Faktor Emisi BBM (kg CO₂ per km)")
    ef_mobil = st.number_input("Faktor emisi mobil", value=0.192)
    ef_motor = st.number_input("Faktor emisi motor", value=0.075)

    st.subheader("Rentang Tahun Simulasi")
    tahun_awal = st.number_input("Tahun mulai", value=2025)
    tahun_akhir = st.number_input("Tahun akhir", value=2045)

    submit = st.form_submit_button("RUN SIMULATION")

# ================================================================
#  PERHITUNGAN — setelah RUN
# ================================================================

if submit:

    years = np.arange(tahun_awal, tahun_akhir + 1)

    results = []

    P_M = {"Do Nothing": P_M_do, "Moderat": P_M_mod, "Optimistis": P_M_opt}
    P_W = {"Do Nothing": P_W_do, "Moderat": P_W_mod, "Optimistis": P_W_opt}

    for year in years:
        t = year - 2024

        N_mobil = mobil_2024 * (1 + growth) ** t
        N_motor = motor_2024 * (1 + growth) ** t

        private = prop_mobil_privat * N_mobil + prop_motor_privat * N_motor
        rental = prop_mobil_rental * N_mobil + prop_motor_rental * N_motor

        row = {"Tahun": year}

        for s in P_M.keys():
            EV_M = P_M[s] * private
            EV_W = P_W[s] * rental
            row[f"EV Total {s}"] = round(EV_M + EV_W)

        results.append(row)

    df_ev = pd.DataFrame(results)

    st.header("📊 Tabel Proyeksi EV per Skenario")
    st.dataframe(df_ev)

    # ============================================================
    # Grafik EV Total — Diperbaiki (Sumbu Y jutaan)
    # ============================================================

    def juta(x, pos):
        return f"{x/1_000_000:.1f}M"

    st.subheader("📉 Grafik Proyeksi EV per Skenario")
    fig, ax = plt.subplots(figsize=(10, 5))

    for s in P_M.keys():
        ax.plot(df_ev["Tahun"], df_ev[f"EV Total {s}"], linewidth=3, label=s)

    ax.set_xlabel("Tahun")
    ax.set_ylabel("Jumlah EV (dalam juta)")
    ax.yaxis.set_major_formatter(FuncFormatter(juta))
    ax.grid(True, linestyle="--", alpha=0.35)
    ax.legend()

    st.pyplot(fig)

    # ============================================================
    # Energi & Emisi per Skenario
    # ============================================================

    energy_results = []

    for _, row in df_ev.iterrows():
        tahun = row["Tahun"]
        entry = {"Tahun": tahun}

        for s in P_M.keys():
            total_ev = row[f"EV Total {s}"]

            EV_mobil = total_ev * prop_mobil
            EV_motor = total_ev * prop_motor

            energi = (
                EV_mobil * km_mobil * kwh_mobil +
                EV_motor * km_motor * kwh_motor
            ) / 1e9    # TWh

            emisi = (
                EV_mobil * km_mobil * ef_mobil +
                EV_motor * km_motor * ef_motor
            ) / 1e9    # Mt CO2

            entry[f"Energi {s}"] = energi
            entry[f"Emisi {s}"] = emisi

        energy_results.append(entry)

    df_energy = pd.DataFrame(energy_results)

    st.header("⚡ Energi (TWh) per Skenario")
    st.dataframe(df_energy)

    st.header("🌫️ Emisi (Mt CO₂) per Skenario")
    st.dataframe(df_energy)

    # Grafik Energi
    st.subheader("Grafik Energi (TWh)")
    fig2, ax2 = plt.subplots(figsize=(10, 5))
    for s in P_M.keys():
        ax2.plot(df_energy["Tahun"], df_energy[f"Energi {s}"], linewidth=3, label=s)
    ax2.grid(True, linestyle="--", alpha=0.35)
    ax2.legend()
    st.pyplot(fig2)

    # Grafik Emisi
    st.subheader("Grafik Emisi (Mt CO₂)")
    fig3, ax3 = plt.subplots(figsize=(10, 5))
    for s in P_M.keys():
        ax3.plot(df_energy["Tahun"], df_energy[f"Emisi {s}"], linewidth=3, label=s)
    ax3.grid(True, linestyle="--", alpha=0.35)
    ax3.legend()
    st.pyplot(fig3)

    # Download
    st.subheader("📥 Download CSV (EV + Energi + Emisi)")
    merged = df_ev.merge(df_energy, on="Tahun")
    st.download_button(
        label="Download CSV",
        data=merged.to_csv(index=False),
        file_name="ev_results.csv",
        mime="text/csv"
    )
