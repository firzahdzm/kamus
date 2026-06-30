# Kamus BST — Glossary CLI

Program kamus istilah berbasis **Binary Search Tree (BST)** untuk tugas
Struktur Data. Tiap node menyimpan satu **kata** (kunci) dan **definisi**-nya.
Posisi node ditentukan urutan abjad: kata yang lebih awal abjadnya ke kiri,
yang lebih akhir ke kanan. Pencarian, penambahan, dan penghapusan memanfaatkan
sifat terurut ini.

## Struktur file

| File               | Isi                                                          |
|--------------------|--------------------------------------------------------------|
| `glossary.py`      | Class `Node` dan `GlossaryBST` — seluruh logika struktur data |
| `main.py`          | Menu interaktif (CLI) yang memanggil operasi `GlossaryBST`    |
| `test_glossary.py` | 35 unit test yang membuktikan tiap operasi benar             |
| `kamus.json`       | Contoh data tersimpan (format persistensi)                   |

Logika BST (`glossary.py`) sengaja dipisah dari antarmuka (`main.py`) supaya
mudah diuji dan dibahas terpisah.

## Cara menjalankan program

```bash
cd kamus-cli
python3 main.py
```

Saat dijalankan, kamus otomatis diisi 6 istilah contoh agar langsung bisa
dipakai untuk demo. Menu yang tersedia:

```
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
=======================================
```

## Cara menjalankan tes

```bash
cd kamus-cli
python3 -m unittest -v
```

Semua 35 tes harus `OK`. Tes memakai pustaka standar `unittest`, jadi tidak
perlu instalasi tambahan.

## Operasi yang didukung

| Method (`GlossaryBST`)        | Kegunaan                                            |
|-------------------------------|----------------------------------------------------|
| `insert(kata, definisi)`      | Sisipkan istilah baru (tolak jika sudah ada)       |
| `search(kata)`                | Kembalikan `(definisi, jejak)` penelusuran         |
| `delete(kata)`                | Hapus istilah — menangani 3 kasus                  |
| `inorder()`                   | List `(kata, definisi)` urut abjad                 |
| `edit(kata, definisi_baru)`   | Ubah definisi tanpa mengubah struktur pohon        |
| `height()`                    | Tinggi pohon (jalur akar-ke-daun terpanjang)       |
| `render()` / `display()`      | Gambar pohon dalam bentuk ASCII                    |
| `to_json(path)` / `from_json` | Simpan / muat kamus ke file JSON                   |

Catatan: semua perbandingan kata **tidak peka huruf besar/kecil**
(`kata.lower()`), sehingga "Zebra" tetap dianggap lebih besar dari "apel" dan
mencari "heap" tetap menemukan "Heap".

## Cara kerja singkat

**Aturan BST:** untuk setiap node berlaku `kiri < akar < kanan`. Karena itu,
mencari sebuah kata cukup membandingkannya dengan node saat ini lalu turun ke
kiri atau kanan — separuh kemungkinan terbuang di tiap langkah. Pada pohon yang
seimbang, pencarian rata-rata **O(log n)**.

**Inorder = terurut.** Menelusuri pohon dengan urutan kiri → akar → kanan
otomatis menghasilkan data urut abjad, tanpa proses pengurutan terpisah.

**Penghapusan, 3 kasus:**
1. Node daun → cukup dilepas.
2. Node dengan 1 anak → digantikan oleh anak tunggalnya.
3. Node dengan 2 anak → isinya diganti **penerus inorder** (kata terkecil di
   subpohon kanan), lalu penerus itu dihapus dari subpohon kanan.

## Contoh struktur pohon

Memasukkan istilah dengan urutan `Heap, Array, Queue, BST, Stack, Graph`
menghasilkan pohon yang tidak rata berikut (lihat menu 6):

```
│       ┌── Stack
│   ┌── Queue
── Heap
    │       ┌── Graph
    │   ┌── BST
    └── Array
```

Pohon digambar miring: akar di kiri, subpohon kanan di atas, subpohon kiri di
bawah. Hasil `inorder` dari pohon ini: **Array, BST, Graph, Heap, Queue, Stack**
(urut abjad).

Contoh jejak penelusuran saat mencari `Graph`:

```
Heap -> Array -> BST -> Graph
```

## Keterbatasan & solusi (poin untuk laporan)

- **Pohon bisa miring.** Jika kata dimasukkan dalam urutan yang sudah terurut
  (mis. A, B, C, D, E), pohon merosot menjadi seperti *linked list*: setiap node
  hanya punya anak kanan. Tinggi pohon menjadi sama dengan jumlah node, dan
  pencarian melambat dari **O(log n)** menjadi **O(n)**. Method `height()` bisa
  dipakai untuk menunjukkan gejala ini.
- **Solusi lanjutan:** gunakan pohon yang menyeimbangkan diri secara otomatis,
  seperti **AVL Tree** atau **Red-Black Tree**, yang menjaga tinggi tetap
  ~log n sehingga performa pencarian tetap terjamin.

## Ringkasan poin laporan

1. Jelaskan aturan BST (`kiri < akar < kanan`) dan kenapa pencarian efisien.
2. Tunjukkan bahwa `inorder` menghasilkan data urut abjad otomatis.
3. Tunjukkan 3 kasus penghapusan dengan contoh pada pohon di atas.
4. Sebutkan keterbatasan pohon miring (O(n)) dan solusinya (AVL / Red-Black).
