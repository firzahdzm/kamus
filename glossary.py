"""
GlossaryBST — kamus istilah berbasis Binary Search Tree (BST).

Tiap node menyimpan satu pasangan (kata, definisi). Posisi node ditentukan
urutan abjad kata: kata yang lebih awal abjadnya ke kiri, lebih akhir ke kanan.
Perbandingan dilakukan tanpa peduli huruf besar/kecil sehingga "Zebra" tetap
dianggap lebih besar dari "apel".
"""

import json


def _kunci(kata):
    """Bentuk kunci pembanding: tanpa spasi pinggir dan tanpa beda kapital."""
    return kata.strip().lower()


class Node:
    """Satu simpul pohon: satu kata + definisinya, plus anak kiri & kanan."""

    def __init__(self, kata, definisi):
        self.kata = kata          # disimpan apa adanya (untuk ditampilkan)
        self.definisi = definisi
        self.left = None          # anak kiri  -> kata lebih awal abjad
        self.right = None         # anak kanan -> kata lebih akhir abjad


class GlossaryBST:
    """Pohon pencarian biner yang dipakai sebagai kamus istilah."""

    def __init__(self):
        self.root = None
        self._jumlah = 0

    def __len__(self):
        return self._jumlah

    # ------------------------------------------------------------------ insert
    def insert(self, kata, definisi):
        """Sisipkan istilah baru.

        Kembalikan True jika berhasil ditambah, False jika kata kosong atau
        sudah ada (definisi lama tidak ditimpa — gunakan edit() untuk itu).
        """
        if _kunci(kata) == "":
            return False
        ditambah, self.root = self._insert(self.root, kata, definisi)
        if ditambah:
            self._jumlah += 1
        return ditambah

    def _insert(self, node, kata, definisi):
        """Helper rekursif. Kembalikan (berhasil?, subpohon hasil)."""
        if node is None:
            return True, Node(kata, definisi)        # slot kosong ketemu
        if _kunci(kata) < _kunci(node.kata):
            ditambah, node.left = self._insert(node.left, kata, definisi)
        elif _kunci(kata) > _kunci(node.kata):
            ditambah, node.right = self._insert(node.right, kata, definisi)
        else:
            ditambah = False                         # kata sudah ada -> tolak
        return ditambah, node

    # ----------------------------------------------------------------- inorder
    def inorder(self):
        """Kembalikan list (kata, definisi) terurut abjad (kiri-akar-kanan)."""
        hasil = []
        self._inorder(self.root, hasil)
        return hasil

    def _inorder(self, node, hasil):
        if node is None:
            return
        self._inorder(node.left, hasil)
        hasil.append((node.kata, node.definisi))
        self._inorder(node.right, hasil)

    # ------------------------------------------------------------------ search
    def search(self, kata):
        """Cari istilah secara iteratif menuruni pohon.

        Kembalikan (definisi, jejak). `jejak` adalah daftar kata yang dilewati
        selama penelusuran — berguna untuk memperlihatkan jalur pencarian,
        mis. "Heap -> Array -> BST -> Graph". Jika tidak ketemu, definisi None
        dan jejak berisi jalur yang sempat ditelusuri sampai mentok.
        """
        target = _kunci(kata)
        node = self.root
        jejak = []
        while node is not None:
            jejak.append(node.kata)
            if target == _kunci(node.kata):
                return node.definisi, jejak          # ketemu
            if target < _kunci(node.kata):
                node = node.left
            else:
                node = node.right
        return None, jejak                           # tidak ada

    # ------------------------------------------------------------------ delete
    def delete(self, kata):
        """Hapus istilah. Kembalikan True jika terhapus, False jika tak ada."""
        terhapus, self.root = self._delete(self.root, kata)
        if terhapus:
            self._jumlah -= 1
        return terhapus

    def _delete(self, node, kata):
        """Helper rekursif. Kembalikan (terhapus?, subpohon hasil)."""
        if node is None:
            return False, None                       # kata tidak ditemukan

        if _kunci(kata) < _kunci(node.kata):
            terhapus, node.left = self._delete(node.left, kata)
            return terhapus, node
        if _kunci(kata) > _kunci(node.kata):
            terhapus, node.right = self._delete(node.right, kata)
            return terhapus, node

        # Ketemu node yang mau dihapus -> tangani 3 kasus.
        if node.left is None:                        # 0 atau hanya anak kanan
            return True, node.right
        if node.right is None:                       # hanya anak kiri
            return True, node.left

        # Punya 2 anak: ganti isi node dengan penerus inorder, yaitu kata
        # terkecil di subpohon kanan, lalu hapus penerus itu dari subpohon kanan.
        penerus = self._termini(node.right)
        node.kata, node.definisi = penerus.kata, penerus.definisi
        _, node.right = self._delete(node.right, penerus.kata)
        return True, node

    def _termini(self, node):
        """Kembalikan node paling kiri (kata terkecil) dari subpohon `node`."""
        while node.left is not None:
            node = node.left
        return node

    # -------------------------------------------------------------------- edit
    def edit(self, kata, definisi_baru):
        """Ubah definisi istilah yang sudah ada (struktur tidak berubah).

        Kembalikan True jika kata ditemukan & diperbarui, False jika tak ada.
        """
        node = self._cari_node(kata)
        if node is None:
            return False
        node.definisi = definisi_baru
        return True

    def _cari_node(self, kata):
        """Kembalikan node milik `kata`, atau None. Versi internal search()."""
        target = _kunci(kata)
        node = self.root
        while node is not None:
            if target == _kunci(node.kata):
                return node
            node = node.left if target < _kunci(node.kata) else node.right
        return None

    # ----------------------------------------------------------- persistensi
    def _preorder(self, node, hasil):
        """Kumpulkan node secara preorder (akar-kiri-kanan)."""
        if node is None:
            return
        hasil.append({"kata": node.kata, "definisi": node.definisi})
        self._preorder(node.left, hasil)
        self._preorder(node.right, hasil)

    def to_json(self, path):
        """Simpan seluruh kamus ke file JSON.

        Entri disimpan dalam urutan preorder; saat dimuat ulang dengan
        memasukkannya kembali satu per satu, bentuk pohon yang sama terbentuk.
        """
        entries = []
        self._preorder(self.root, entries)
        data = {"version": 1, "entries": entries}
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def from_json(self, path):
        """Muat kamus dari file JSON, mengganti seluruh isi yang sekarang."""
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        self.root = None                 # buang isi lama
        self._jumlah = 0
        for entri in data.get("entries", []):
            self.insert(entri["kata"], entri["definisi"])

    # ------------------------------------------------------------ height & view
    def height(self):
        """Tinggi pohon = jumlah simpul pada jalur akar-ke-daun terpanjang.

        Kamus kosong = 0, satu node = 1. Pohon yang miring (kata dimasukkan
        sudah terurut) punya tinggi = jumlah node -> pencarian melambat O(n).
        """
        return self._height(self.root)

    def _height(self, node):
        if node is None:
            return 0
        return 1 + max(self._height(node.left), self._height(node.right))

    def render(self):
        """Kembalikan gambar pohon (ASCII) sebagai string.

        Pohon digambar miring: akar di kiri, subpohon kanan di atas dan subpohon
        kiri di bawah, sehingga membaca dari atas ke bawah mengikuti bentuk
        pohon. Mengembalikan string agar mudah diuji; lihat display() untuk
        mencetaknya.
        """
        if self.root is None:
            return "(kamus kosong)"
        baris = []
        self._render(self.root, "", "akar", baris)
        return "\n".join(baris)

    def _render(self, node, prefix, posisi, baris):
        if node is None:
            return
        # Subpohon kanan digambar lebih dulu (muncul di atas).
        if node.right is not None:
            prefix_anak = prefix + ("    " if posisi == "kanan" else "│   ")
            self._render(node.right, prefix_anak, "kanan", baris)

        if posisi == "akar":
            penghubung = "── "
        elif posisi == "kanan":
            penghubung = "┌── "
        else:
            penghubung = "└── "
        baris.append(prefix + penghubung + node.kata)

        # Lalu subpohon kiri (muncul di bawah).
        if node.left is not None:
            prefix_anak = prefix + ("│   " if posisi == "kanan" else "    ")
            self._render(node.left, prefix_anak, "kiri", baris)

    def display(self):
        """Cetak visualisasi pohon ke layar."""
        print(self.render())
