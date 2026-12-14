import random
import statistics
import time

import pandas as pd
import streamlit as st


# ---------- ALGORITMA ----------
def merge(kiri, kanan, kunci):
    """Gabungkan dua list yang sudah urut (dipakai kedua versi)."""
    hasil = []
    i = j = 0
    while i < len(kiri) and j < len(kanan):
        if kiri[i][kunci] <= kanan[j][kunci]:
            hasil.append(kiri[i])
            i += 1
        else:
            hasil.append(kanan[j])
            j += 1
    hasil.extend(kiri[i:])
    hasil.extend(kanan[j:])
    return hasil


def merge_sort_rekursif(data, kunci):
    """Top-down: belah dua, urutkan masing-masing, lalu gabungkan."""
    if len(data) <= 1:
        return data
    tengah = len(data) // 2
    kiri = merge_sort_rekursif(data[:tengah], kunci)
    kanan = merge_sort_rekursif(data[tengah:], kunci)
    return merge(kiri, kanan, kunci)


def merge_sort_iteratif(data, kunci):
    """Bottom-up: gabungkan blok ukuran 1, 2, 4, 8, ..."""
    hasil = data[:]
    n = len(hasil)
    lebar = 1
    while lebar < n:
        for awal in range(0, n, 2 * lebar):
            kiri = hasil[awal:awal + lebar]
            kanan = hasil[awal + lebar:awal + 2 * lebar]
            hasil[awal:awal + 2 * lebar] = merge(kiri, kanan, kunci)
        lebar *= 2
    return hasil


ALGORITMA = {"Iteratif": merge_sort_iteratif, "Rekursif": merge_sort_rekursif}


def ukur(fungsi, data, kunci, ulang=5):
    """Median waktu (milidetik) dari beberapa kali percobaan."""
    waktu = []
    for _ in range(ulang):
        mulai = time.perf_counter()
        fungsi(data, kunci)
        waktu.append((time.perf_counter() - mulai) * 1000)
    return statistics.median(waktu)


# ---------- DATA ----------
def data_contoh(n):
    return [{"title": f"Produk contoh {i}", "price": round(random.uniform(1, 500), 2),
             "stars": round(random.uniform(1, 5), 1), "reviews": random.randint(0, 5000)}
            for i in range(n)]


@st.cache_data
def baca_csv(file):
    df = pd.read_csv(file, usecols=["title", "price", "stars", "reviews"])
    df = df.dropna()
    df = df[df["price"] > 0]
    return df.sample(min(len(df), 100_000), random_state=1).to_dict("records")


# ---------- TAMPILAN ----------
st.title("Merge Sort Produk E-Commerce: Iteratif vs Rekursif")

file = st.file_uploader("Upload CSV Amazon Products (kosongkan untuk data contoh acak)", type="csv")
random.seed(1)
semua = baca_csv(file) if file else data_contoh(100_000)
if not file:
    st.info("Sedang memakai data contoh buatan, bukan data Amazon.")

pilihan = st.multiselect("Algoritma", list(ALGORITMA), default=list(ALGORITMA))
kunci = st.selectbox("Urutkan berdasarkan", ["price", "stars"])
n_maks = st.number_input("Input size maksimum", 1, len(semua), min(10_000, len(semua)))
kondisi = st.selectbox("Kondisi data awal", ["Acak", "Sudah urut", "Terbalik"])

if st.button("Jalankan") and pilihan:
    ukuran = sorted({x for x in [1, 10, 100, 500, 1000, 5000, 10_000, 50_000, 100_000]
                     if x < n_maks} | {n_maks})
    baris = []
    progres = st.progress(0.0)
    for i, n in enumerate(ukuran):
        data = semua[:n]
        if kondisi != "Acak":
            data = sorted(data, key=lambda p: p[kunci], reverse=(kondisi == "Terbalik"))
        catatan = {"n": n}
        for nama in pilihan:
            catatan[f"{nama} (ms)"] = ukur(ALGORITMA[nama], data, kunci)
        baris.append(catatan)
        progres.progress((i + 1) / len(ukuran))

    tabel = pd.DataFrame(baris)
    st.subheader("Tabel running time")
    st.dataframe(tabel.style.format({k: "{:.4f}" for k in tabel.columns if k != "n"}),
                 hide_index=True)
    st.subheader("Grafik running time")
    st.line_chart(tabel.set_index("n"), x_label="Input size (n)", y_label="Waktu (ms)")
    st.subheader(f"10 produk teratas (urut {kunci}, kecil ke besar)")
    st.dataframe(pd.DataFrame(ALGORITMA[pilihan[0]](data, kunci)[:10]), hide_index=True)
