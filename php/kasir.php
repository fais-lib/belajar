<?php

echo "\n";
echo "=== APLIKASI KASIR SEDERHANA ===\n";

echo "Masukkan nama barang: ";
$nama = trim(fgets(STDIN));

echo "Masukkan harga barang: ";
$harga = (int) trim(fgets(STDIN));

echo "Masukkan jumlah barang: ";
$jumlah = (int) trim(fgets(STDIN));

// Menghitung total harga
$total = $harga * $jumlah;

// Diskon
if ($total >= 100000) {
    $diskon = $total * 0.10;
} else {
    $diskon = 0;
}

// Menghitung pembayaran
$bayar = $total - $diskon;

echo "\n=== STRUK PEMBELIAN ===\n";
echo "Nama Barang : $nama\n";
echo "Harga       : Rp$harga\n";
echo "Jumlah      : $jumlah\n";
echo "Total       : Rp$total\n";
echo "Diskon      : Rp$diskon\n";
echo "------------------------\n";
echo "Total Bayar : Rp$bayar\n";

echo "\nTerima kasih sudah berbelanja!\n\n";

?>