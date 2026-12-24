import os
import pandas as pd
import matplotlib.pyplot as plt

# Pastikan folder output tersedia secara otomatis
os.makedirs('output', exist_ok=True)

# 1. Membaca data log pencarian OPAC dari folder 'data/'
file_excel = 'data/data_opac_dan_usulan_koleksi.xlsx'
df = pd.read_excel(file_excel, sheet_name='Log_OPAC')

# 2. Data Cleaning (Pembersihan Teks Pencarian)
df['Kata_Kunci_Bersih'] = df['Kata_Kunci_OPAC'].str.strip().str.lower()

# 3. Analisis 1: Pencarian Gagal (Zero-Result Searches)
pencarian_nol = df[df['Jumlah_Hasil_Ditemukan'] == 0]
topik_kosong = pencarian_nol['Kata_Kunci_Bersih'].value_counts()

print("=== TOPIK YANG SERING DICARI TAPI KOLEKSINYA NOL (GAP ANALYSIS) ===")
print(topik_kosong)
print()

# 4. Analisis 2: Prioritas Pengadaan Buku Baru & Estimasi Anggaran
df_usulan = df.dropna(subset=['Usulan_Judul_Buku']).copy()

prioritas_pengadaan = df_usulan.groupby(['Usulan_Judul_Buku', 'Subjek_Usulan']).agg(
    Jumlah_Pengusul=('ID_Log', 'count'),
    Harga_Satuan=('Estimasi_Harga_Rp', 'first')
).reset_index()

prioritas_pengadaan = prioritas_pengadaan.sort_values(by='Jumlah_Pengusul', ascending=False)
total_anggaran = prioritas_pengadaan['Harga_Satuan'].sum()

print("=== REKOMENDASI PRIORITAS PENGADAAN BUKU BARU ===")
print(prioritas_pengadaan.to_string(index=False))
print(f"\nTotal Estimasi Anggaran (1 eksemplar per judul): Rp {total_anggaran:,}\n")

# 5. Ekspor ke Excel Laporan Keputusan Pengadaan di folder 'output/'
output_excel = 'output/rekomendasi_pengadaan_koleksi.xlsx'
with pd.ExcelWriter(output_excel) as writer:
    topik_kosong.to_frame(name='Jumlah_Pencarian_Nol').to_excel(writer, sheet_name='Pencarian_Nol')
    prioritas_pengadaan.to_excel(writer, sheet_name='Prioritas_Pengadaan', index=False)

print(f"File '{output_excel}' berhasil dibuat!")

# 6. Visualisasi Grafik Horizontal & Simpan ke folder 'output/'
plt.figure(figsize=(9, 4.5))
topik_kosong.sort_values().plot(kind='barh', color='#D84315')

plt.title('Topik Pencarian OPAC dengan Hasil Nol (Kebutuhan Koleksi Baru)', fontsize=12, fontweight='bold')
plt.xlabel('Frekuensi Dicari Pengguna', fontsize=10)
plt.ylabel('Kata Kunci Pencarian', fontsize=10)
plt.grid(axis='x', linestyle='--', alpha=0.5)

plt.tight_layout()
output_grafik = 'output/grafik_pencarian_nol.png'
plt.savefig(output_grafik, dpi=300)
print(f"Grafik '{output_grafik}' berhasil disimpan!")
plt.show()
