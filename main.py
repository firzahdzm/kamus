"""
main.py — antarmuka menu (CLI) untuk Kamus BST.

Menyatukan semua operasi GlossaryBST (lihat glossary.py) ke dalam menu
interaktif. Saat dijalankan, kamus diisi beberapa istilah contoh agar langsung
bisa dipakai untuk demo/presentasi.

Cara menjalankan:

    python3 main.py
"""

from glossary import GlossaryBST

FILE_DEFAULT = "kamus.json"

# Data uji (lihat draft desain bagian 7). Urutan masuk sengaja dibuat acak
# supaya pohonnya tidak rata sehingga lebih menarik untuk dibahas.
DATA_DEMO = [
    ("Heap", "struktur pohon untuk antrian prioritas"),
    ("Array", "kumpulan elemen berurutan dengan indeks"),
    ("Queue", "struktur FIFO (masuk pertama keluar pertama)"),
    ("BST", "binary tree dengan aturan kiri < akar < kanan"),
    ("Stack", "struktur LIFO (masuk terakhir keluar pertama)"),
    ("Graph", "kumpulan simpul yang terhubung oleh sisi"),
]

MENU = """
============== KAMUS BST ==============
1. Tambah istilah
2. Cari istilah
3. Hapus istilah
4. Tampilkan semua (A-Z)
5. Edit definisi
6. Lihat struktur pohon
7. Simpan ke file
8. Muat dari file
0. Keluar
======================================="""


def minta(teks):
    """Baca input dari pengguna dan buang spasi di pinggir."""
    return input(teks).strip()


# --------------------------------------------------------------------- aksi
def aksi_tambah(kamus):
    kata = minta("Kata          : ")
    if kata == "":
        print(">> Gagal: kata tidak boleh kosong.")
        return
    definisi = minta("Definisi      : ")
    if definisi == "":
        print(">> Gagal: definisi tidak boleh kosong.")
        return
    if kamus.insert(kata, definisi):
        print(f">> Berhasil menambah '{kata}'.")
    else:
        print(f">> '{kata}' sudah ada. Pakai menu 5 (Edit) untuk mengubah definisi.")


def aksi_cari(kamus):
    kata = minta("Cari kata     : ")
    if kata == "":
        print(">> Gagal: kata tidak boleh kosong.")
        return
    definisi, jejak = kamus.search(kata)
    if jejak:
        print("   Jejak telusur:", " -> ".join(jejak))
    if definisi is not None:
        print(f">> Ketemu! {kata}: {definisi}")
    else:
        print(f">> '{kata}' tidak ada di kamus.")


def aksi_hapus(kamus):
    kata = minta("Hapus kata    : ")
    if kata == "":
        print(">> Gagal: kata tidak boleh kosong.")
        return
    if kamus.delete(kata):
        print(f">> '{kata}' berhasil dihapus.")
    else:
        print(f">> '{kata}' tidak ada di kamus.")


def aksi_tampilkan(kamus):
    isi = kamus.inorder()
    if not isi:
        print(">> Kamus masih kosong.")
        return
    print(f"--- Isi kamus ({len(isi)} istilah, urut A-Z) ---")
    for nomor, (kata, definisi) in enumerate(isi, start=1):
        print(f"{nomor:>2}. {kata:<10}: {definisi}")


def aksi_edit(kamus):
    kata = minta("Edit kata     : ")
    if kata == "":
        print(">> Gagal: kata tidak boleh kosong.")
        return
    definisi_lama, _ = kamus.search(kata)
    if definisi_lama is None:
        print(f">> '{kata}' tidak ada di kamus.")
        return
    print(f"   Definisi lama : {definisi_lama}")
    definisi_baru = minta("Definisi baru : ")
    if definisi_baru == "":
        print(">> Dibatalkan: definisi baru kosong.")
        return
    kamus.edit(kata, definisi_baru)
    print(f">> Definisi '{kata}' diperbarui.")


def aksi_struktur(kamus):
    print("--- Struktur pohon BST ---")
    kamus.display()
    print(f"(tinggi pohon: {kamus.height()}, jumlah istilah: {len(kamus)})")


def aksi_simpan(kamus):
    path = minta(f"Nama file [{FILE_DEFAULT}]: ") or FILE_DEFAULT
    try:
        kamus.to_json(path)
        print(f">> {len(kamus)} istilah disimpan ke '{path}'.")
    except OSError as e:
        print(f">> Gagal menyimpan: {e}")


def aksi_muat(kamus):
    path = minta(f"Nama file [{FILE_DEFAULT}]: ") or FILE_DEFAULT
    try:
        kamus.from_json(path)
        print(f">> {len(kamus)} istilah dimuat dari '{path}'.")
    except FileNotFoundError:
        print(f">> File '{path}' tidak ditemukan.")
    except (OSError, ValueError, KeyError) as e:
        print(f">> Gagal memuat (file rusak?): {e}")


# --------------------------------------------------------------------- loop
ROUTER = {
    "1": aksi_tambah,
    "2": aksi_cari,
    "3": aksi_hapus,
    "4": aksi_tampilkan,
    "5": aksi_edit,
    "6": aksi_struktur,
    "7": aksi_simpan,
    "8": aksi_muat,
}


def main():
    kamus = GlossaryBST()
    for kata, definisi in DATA_DEMO:
        kamus.insert(kata, definisi)
    print(f"Selamat datang! Kamus diisi {len(kamus)} istilah contoh untuk demo.")

    while True:
        print(MENU)
        try:
            pilih = minta("Pilih menu: ")
        except (EOFError, KeyboardInterrupt):
            print("\nSampai jumpa!")
            break

        if pilih == "0":
            print("Sampai jumpa!")
            break

        aksi = ROUTER.get(pilih)
        if aksi is None:
            print(">> Pilihan tidak dikenal. Masukkan angka yang ada di menu.")
            continue

        try:
            aksi(kamus)
        except (EOFError, KeyboardInterrupt):
            print("\nSampai jumpa!")
            break


if __name__ == "__main__":
    main()
