import os
import pandas as pd
import matplotlib.pyplot as plt
from openpyxl.styles import Font, PatternFill, Alignment

# Pastikan folder output tersedia otomatis
os.makedirs('output', exist_ok=True)

# 1. Membaca 358 baris log akses repositori dari folder 'data/'
file_excel = 'data/data_repositori_digital.xlsx'
df = pd.read_excel(file_excel, sheet_name='Log_Repositori')

print(f"Total log mentah terbaca : {len(df)} baris")

# 2. Data Cleaning & Ekstraksi Waktu (Time-Series)
df_bersih = df.drop_duplicates(subset=['ID_Akses']).copy()

# Mengubah kolom teks Waktu_Akses menjadi format tanggal & jam asli Python
df_bersih['Waktu_Akses'] = pd.to_datetime(df_bersih['Waktu_Akses'])
df_bersih['Bulan_Angka'] = df_bersih['Waktu_Akses'].dt.month
df_bersih['Nama_Bulan'] = df_bersih['Waktu_Akses'].dt.strftime('%B')
df_bersih['Jam_Akses'] = df_bersih['Waktu_Akses'].dt.hour

print(f"Total log bersih         : {len(df_bersih)} baris\n")

# 3. Analisis Data Mendalam
# A. Tren Akses & Unduhan per Bulan (diurutkan sesuai kalender)
tren_bulanan = df_bersih.groupby(['Bulan_Angka', 'Nama_Bulan']).agg(
    Total_Kunjungan=('ID_Akses', 'count'),
    Total_Unduh_PDF=('Unduh_FullText', 'sum')
).reset_index().sort_values('Bulan_Angka').drop(columns='Bulan_Angka')

print("=== TREN KUNJUNGAN & UNDUHAN REPOSITORI PER BULAN ===")
print(tren_bulanan.to_string(index=False))
print()

# B. Aktivitas Akses Berdasarkan Jam (Pola Sibuk Server/Pemustaka)
pola_jam = df_bersih['Jam_Akses'].value_counts().sort_index()
jam_tersibuk = pola_jam.idxmax()
print(f"Jam akses paling ramai   : Pukul {jam_tersibuk:02d}:00 ({pola_jam.max()} akses)\n")

# C. Kontribusi & Tingkat Unduhan per Program Studi
rekap_prodi = df_bersih.groupby(['Prodi', 'Fakultas']).agg(
    Jumlah_Akses=('ID_Akses', 'count'),
    Total_Unduh=('Unduh_FullText', 'sum')
).reset_index().sort_values(by='Jumlah_Akses', ascending=False)

rekap_prodi['Persentase_Unduh (%)'] = (rekap_prodi['Total_Unduh'] / rekap_prodi['Jumlah_Akses'] * 100).round(1)

print("=== PERINGKAT AKSES & UNDUHAN PER PROGRAM STUDI ===")
print(rekap_prodi.to_string(index=False))
print()

# 4. Ekspor ke Excel dengan Auto-Fit Lebar Kolom & Styling Header
output_excel = 'output/laporan_repositori_digital.xlsx'
with pd.ExcelWriter(output_excel, engine='openpyxl') as writer:
    tren_bulanan.to_excel(writer, sheet_name='Tren_Bulanan', index=False)
    rekap_prodi.to_excel(writer, sheet_name='Rekap_Per_Prodi', index=False)
    df_bersih.drop(columns=['Bulan_Angka']).to_excel(writer, sheet_name='Log_Bersih', index=False)
    
    # Styling warna header & auto-fit lebar kolom di setiap sheet
    header_fill = PatternFill(start_color='1B5E20', end_color='1B5E20', fill_type='solid')
    header_font = Font(color='FFFFFF', bold=True)
    
    for sheet_name in writer.sheets:
        ws = writer.sheets[sheet_name]
        ws.freeze_panes = 'A2'  # Membekukan baris judul paling atas
        
        for col_cells in ws.columns:
            # Beri gaya pada sel header (baris 1)
            header_cell = col_cells[0]
            header_cell.fill = header_fill
            header_cell.font = header_font
            header_cell.alignment = Alignment(horizontal='center', vertical='center')
            
            # Hitung panjang teks terpanjang agar kolom tidak terpotong
            max_length = max(len(str(cell.value or '')) for cell in col_cells)
            col_letter = header_cell.column_letter
            ws.column_dimensions[col_letter].width = max_length + 5

print(f"File '{output_excel}' berhasil dibuat dengan lebar kolom otomatis!")

# 5. Visualisasi Gabungan (2 Grafik dalam 1 Gambar)
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

# Grafik Kiri: Tren Garis Bulanan (Kunjungan vs Unduh PDF)
ax1.plot(tren_bulanan['Nama_Bulan'], tren_bulanan['Total_Kunjungan'], marker='o', linewidth=2, color='#1565C0', label='Total Kunjungan')
ax1.plot(tren_bulanan['Nama_Bulan'], tren_bulanan['Total_Unduh_PDF'], marker='s', linewidth=2, color='#2E7D32', label='Unduh Full-Text PDF')
ax1.set_title('Tren Kunjungan & Unduhan per Bulan', fontsize=12, fontweight='bold')
ax1.set_ylabel('Jumlah Aktivitas')
ax1.tick_params(axis='x', rotation=45)
ax1.grid(True, linestyle='--', alpha=0.5)
ax1.legend()

# Grafik Kanan: Pola Jam Sibuk Pengakses (Bar Chart)
pola_jam.plot(kind='bar', ax=ax2, color='#EF6C00')
ax2.set_title('Distribusi Jam Akses Repositori (00:00 - 23:00)', fontsize=12, fontweight='bold')
ax2.set_xlabel('Jam (WIB)')
ax2.set_ylabel('Frekuensi Akses')
ax2.tick_params(axis='x', rotation=0)
ax2.grid(axis='y', linestyle='--', alpha=0.5)

plt.tight_layout()
output_grafik = 'output/dashboard_repositori_digital.png'
plt.savefig(output_grafik, dpi=300)
print(f"Dashboard grafik '{output_grafik}' berhasil disimpan!")
plt.show()