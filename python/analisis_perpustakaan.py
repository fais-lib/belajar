import os
import pandas as pd
import matplotlib.pyplot as plt

# Pastikan folder output tersedia secara otomatis
os.makedirs('output', exist_ok=True)

# 1. Membaca file Excel dari folder 'data/'
file_excel = 'data/data_sirkulasi_perpustakaan.xlsx'
df = pd.read_excel(file_excel, sheet_name='Data_Sirkulasi')

print(f"Jumlah baris awal: {len(df)}")

# 2. Data Cleaning (Pembersihan Data)
df_bersih = df.drop_duplicates(subset=['ID_Transaksi']).copy()
df_bersih['Kategori'] = df_bersih['Kategori'].fillna('Belum Dikategorikan')
df_bersih['Fakultas'] = df_bersih['Fakultas'].fillna('-')

print(f"Jumlah baris setelah dibersihkan: {len(df_bersih)}\n")

# 3. Analisis Data Utama
rekap_kategori = df_bersih['Kategori'].value_counts()
print("=== JUMLAH PEMINJAMAN PER KATEGORI ===")
print(rekap_kategori)
print()

top_buku = df_bersih['Judul_Buku'].value_counts().head(5)
print("=== TOP 5 BUKU PALING SERING DIPINJAM ===")
print(top_buku)
print()

rata_hari = df_bersih['Lama_Pinjam_Hari'].mean()
total_denda = df_bersih['Denda_Rp'].sum()
print(f"Rata-rata lama peminjaman : {rata_hari:.1f} hari")
print(f"Total akumulasi denda     : Rp {total_denda:,}\n")

# 4. Menyimpan hasil rekap ke folder 'output/'
output_excel = 'output/laporan_analisis_perpustakaan.xlsx'
with pd.ExcelWriter(output_excel) as writer:
    df_bersih.to_excel(writer, sheet_name='Data_Bersih', index=False)
    rekap_kategori.to_frame(name='Jumlah_Pinjam').to_excel(writer, sheet_name='Rekap_Kategori')
    top_buku.to_frame(name='Jumlah_Pinjam').to_excel(writer, sheet_name='Top_5_Buku')

print(f"File '{output_excel}' berhasil dibuat!")

# 5. Visualisasi Grafik Batang & Simpan ke folder 'output/'
plt.figure(figsize=(10, 5))
colors = ['#2E7D32', '#1565C0', '#EF6C00', '#6A1B9A', '#00838F', '#C62828', '#546E7A']
rekap_kategori.plot(kind='bar', color=colors[:len(rekap_kategori)])

plt.title('Distribusi Peminjaman Buku per Kategori', fontsize=14, fontweight='bold')
plt.xlabel('Kategori Koleksi', fontsize=11)
plt.ylabel('Jumlah Transaksi', fontsize=11)
plt.xticks(rotation=25, ha='right')
plt.grid(axis='y', linestyle='--', alpha=0.5)

plt.tight_layout()
output_grafik = 'output/grafik_kategori_buku.png'
plt.savefig(output_grafik, dpi=300)
print(f"Gambar '{output_grafik}' berhasil disimpan!")
plt.show()
