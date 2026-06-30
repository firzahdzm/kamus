"""
Unit test untuk GlossaryBST (kamus berbasis Binary Search Tree).

Dipakai untuk membuktikan tiap operasi (insert, search, delete, dst) bekerja
benar. Pakai pustaka standar `unittest` supaya bisa dijalankan tanpa instalasi
tambahan:

    python3 -m unittest -v        # dari dalam folder kamus-cli
    python3 test_glossary.py      # cara lain
"""

import os
import tempfile
import unittest

from glossary import GlossaryBST, Node


class TestInsertDanInorder(unittest.TestCase):
    """Operasi paling dasar: menyisipkan istilah lalu membacanya urut abjad."""

    def test_kamus_baru_kosong(self):
        kamus = GlossaryBST()
        self.assertEqual(len(kamus), 0)
        self.assertEqual(kamus.inorder(), [])

    def test_insert_menambah_satu_istilah(self):
        kamus = GlossaryBST()
        hasil = kamus.insert("Heap", "struktur pohon untuk antrian prioritas")
        self.assertTrue(hasil)
        self.assertEqual(len(kamus), 1)
        self.assertEqual(
            kamus.inorder(),
            [("Heap", "struktur pohon untuk antrian prioritas")],
        )

    def test_inorder_keluar_urut_abjad(self):
        # Urutan masuk sengaja acak; inorder harus mengembalikannya terurut.
        kamus = GlossaryBST()
        for kata in ["Heap", "Array", "Queue", "BST", "Stack", "Graph"]:
            kamus.insert(kata, f"definisi {kata}")
        urutan = [kata for kata, _ in kamus.inorder()]
        self.assertEqual(urutan, ["Array", "BST", "Graph", "Heap", "Queue", "Stack"])

    def test_perbandingan_tidak_peka_huruf_besar_kecil(self):
        # "Zebra" tidak boleh dianggap lebih kecil dari "apel" hanya karena
        # huruf kapital 'Z' (90) < 'a' (97) di ASCII.
        kamus = GlossaryBST()
        kamus.insert("Zebra", "hewan")
        kamus.insert("apel", "buah")
        urutan = [kata for kata, _ in kamus.inorder()]
        self.assertEqual(urutan, ["apel", "Zebra"])

    def test_insert_duplikat_ditolak(self):
        # Kata yang sudah ada (tanpa peduli huruf besar/kecil) tidak ditambah
        # lagi dan definisi lama tidak tertimpa. Untuk ubah definisi -> edit().
        kamus = GlossaryBST()
        kamus.insert("Heap", "definisi asli")
        hasil = kamus.insert("heap", "definisi baru")
        self.assertFalse(hasil)
        self.assertEqual(len(kamus), 1)
        self.assertEqual(kamus.inorder(), [("Heap", "definisi asli")])

    def test_insert_kata_kosong_ditolak(self):
        kamus = GlossaryBST()
        self.assertFalse(kamus.insert("", "apa pun"))
        self.assertFalse(kamus.insert("   ", "spasi saja"))
        self.assertEqual(len(kamus), 0)

    def test_node_menyimpan_field_yang_benar(self):
        n = Node("Heap", "definisi")
        self.assertEqual(n.kata, "Heap")
        self.assertEqual(n.definisi, "definisi")
        self.assertIsNone(n.left)
        self.assertIsNone(n.right)


def _kamus_contoh():
    """Bangun kamus uji dengan bentuk pohon yang tidak rata.

    Urutan masuk: Heap, Array, Queue, BST, Stack, Graph menghasilkan:

        Heap
        ├─(kiri)  Array
        │          └─(kanan) BST
        │                     └─(kanan) Graph
        └─(kanan) Queue
                   └─(kanan) Stack
    """
    kamus = GlossaryBST()
    data = [
        ("Heap", "struktur pohon untuk antrian prioritas"),
        ("Array", "kumpulan elemen berurutan dengan indeks"),
        ("Queue", "struktur FIFO (masuk pertama keluar pertama)"),
        ("BST", "binary tree dengan aturan kiri < akar < kanan"),
        ("Stack", "struktur LIFO (masuk terakhir keluar pertama)"),
        ("Graph", "kumpulan simpul yang terhubung oleh sisi"),
    ]
    for kata, definisi in data:
        kamus.insert(kata, definisi)
    return kamus


class TestSearch(unittest.TestCase):
    """search() mengembalikan (definisi, jejak penelusuran)."""

    def test_search_ketemu_mengembalikan_definisi(self):
        kamus = _kamus_contoh()
        definisi, _ = kamus.search("Graph")
        self.assertEqual(definisi, "kumpulan simpul yang terhubung oleh sisi")

    def test_search_jejak_penelusuran_sampai_node_ketemu(self):
        kamus = _kamus_contoh()
        _, jejak = kamus.search("Graph")
        self.assertEqual(jejak, ["Heap", "Array", "BST", "Graph"])

    def test_search_jejak_ke_cabang_kanan(self):
        kamus = _kamus_contoh()
        definisi, jejak = kamus.search("Stack")
        self.assertEqual(definisi, "struktur LIFO (masuk terakhir keluar pertama)")
        self.assertEqual(jejak, ["Heap", "Queue", "Stack"])

    def test_search_tidak_peka_huruf_besar_kecil(self):
        kamus = _kamus_contoh()
        definisi, _ = kamus.search("hEaP")
        self.assertEqual(definisi, "struktur pohon untuk antrian prioritas")

    def test_search_tidak_ketemu_mengembalikan_none(self):
        kamus = _kamus_contoh()
        definisi, jejak = kamus.search("Linked")
        self.assertIsNone(definisi)
        # Jejak tetap merekam jalur yang sempat ditelusuri sebelum mentok.
        self.assertEqual(jejak, ["Heap", "Queue"])

    def test_search_di_kamus_kosong(self):
        kamus = GlossaryBST()
        definisi, jejak = kamus.search("apa pun")
        self.assertIsNone(definisi)
        self.assertEqual(jejak, [])


class TestDelete(unittest.TestCase):
    """delete() menangani 3 kasus: daun, satu anak, dua anak."""

    def _urutan(self, kamus):
        return [kata for kata, _ in kamus.inorder()]

    def test_delete_daun(self):
        # Graph adalah daun (tanpa anak).
        kamus = _kamus_contoh()
        self.assertTrue(kamus.delete("Graph"))
        self.assertEqual(len(kamus), 5)
        self.assertEqual(self._urutan(kamus), ["Array", "BST", "Heap", "Queue", "Stack"])
        self.assertIsNone(kamus.search("Graph")[0])

    def test_delete_node_satu_anak(self):
        # Queue hanya punya anak kanan (Stack); Stack harus naik menggantikan.
        kamus = _kamus_contoh()
        self.assertTrue(kamus.delete("Queue"))
        self.assertEqual(len(kamus), 5)
        self.assertEqual(self._urutan(kamus), ["Array", "BST", "Graph", "Heap", "Stack"])
        # Stack kini anak kanan langsung dari Heap.
        definisi, jejak = kamus.search("Stack")
        self.assertIsNotNone(definisi)
        self.assertEqual(jejak, ["Heap", "Stack"])

    def test_delete_node_dua_anak_memakai_penerus_inorder(self):
        # Heap (akar) punya 2 anak. Penggantinya = kata terkecil di subpohon
        # kanan = Queue. Struktur tetap valid (inorder tetap urut).
        kamus = _kamus_contoh()
        self.assertTrue(kamus.delete("Heap"))
        self.assertEqual(len(kamus), 5)
        self.assertEqual(kamus.root.kata, "Queue")
        self.assertEqual(self._urutan(kamus), ["Array", "BST", "Graph", "Queue", "Stack"])
        self.assertIsNone(kamus.search("Heap")[0])
        # Definisi Queue ikut terbawa ke posisi akar.
        self.assertEqual(kamus.search("Queue")[0],
                         "struktur FIFO (masuk pertama keluar pertama)")

    def test_delete_tidak_peka_huruf_besar_kecil(self):
        kamus = _kamus_contoh()
        self.assertTrue(kamus.delete("gRaPh"))
        self.assertEqual(len(kamus), 5)

    def test_delete_kata_tidak_ada(self):
        kamus = _kamus_contoh()
        self.assertFalse(kamus.delete("Linked"))
        self.assertEqual(len(kamus), 6)

    def test_delete_di_kamus_kosong(self):
        kamus = GlossaryBST()
        self.assertFalse(kamus.delete("apa pun"))

    def test_delete_satu_satunya_node(self):
        kamus = GlossaryBST()
        kamus.insert("Heap", "definisi")
        self.assertTrue(kamus.delete("Heap"))
        self.assertEqual(len(kamus), 0)
        self.assertIsNone(kamus.root)
        self.assertEqual(kamus.inorder(), [])

    def test_inorder_tetap_urut_setelah_beberapa_delete(self):
        kamus = _kamus_contoh()
        for kata in ["Heap", "Array", "Stack"]:
            kamus.delete(kata)
        urutan = self._urutan(kamus)
        self.assertEqual(urutan, sorted(urutan, key=str.lower))
        self.assertEqual(urutan, ["BST", "Graph", "Queue"])


class TestEdit(unittest.TestCase):
    """edit() mengubah definisi tanpa menyentuh struktur pohon."""

    def test_edit_mengubah_definisi(self):
        kamus = _kamus_contoh()
        self.assertTrue(kamus.edit("Heap", "definisi yang sudah diperbarui"))
        self.assertEqual(kamus.search("Heap")[0], "definisi yang sudah diperbarui")

    def test_edit_tidak_mengubah_struktur_dan_jumlah(self):
        kamus = _kamus_contoh()
        sebelum = [kata for kata, _ in kamus.inorder()]
        kamus.edit("Heap", "definisi baru")
        sesudah = [kata for kata, _ in kamus.inorder()]
        self.assertEqual(sebelum, sesudah)
        self.assertEqual(len(kamus), 6)

    def test_edit_tidak_peka_huruf_besar_kecil(self):
        kamus = _kamus_contoh()
        self.assertTrue(kamus.edit("hEaP", "lewat huruf kecil"))
        self.assertEqual(kamus.search("Heap")[0], "lewat huruf kecil")

    def test_edit_kata_tidak_ada(self):
        kamus = _kamus_contoh()
        self.assertFalse(kamus.edit("Linked", "apa pun"))


class TestPersistensiJSON(unittest.TestCase):
    """Simpan & muat kamus ke/dari file JSON."""

    def setUp(self):
        # File sementara yang otomatis dibersihkan setelah tiap tes.
        fd, self.path = tempfile.mkstemp(suffix=".json")
        os.close(fd)
        self.addCleanup(os.remove, self.path)

    def test_simpan_lalu_muat_isi_sama(self):
        asli = _kamus_contoh()
        asli.to_json(self.path)

        dimuat = GlossaryBST()
        dimuat.from_json(self.path)

        self.assertEqual(len(dimuat), len(asli))
        self.assertEqual(dimuat.inorder(), asli.inorder())

    def test_file_berisi_json_valid(self):
        import json
        _kamus_contoh().to_json(self.path)
        with open(self.path, encoding="utf-8") as f:
            data = json.load(f)
        kata_tersimpan = {e["kata"] for e in data["entries"]}
        self.assertEqual(
            kata_tersimpan,
            {"Heap", "Array", "Queue", "BST", "Stack", "Graph"},
        )

    def test_from_json_mengganti_isi_lama(self):
        lama = GlossaryBST()
        lama.insert("Lama", "harus hilang setelah muat")
        lama.to_json(self.path)

        sekarang = _kamus_contoh()          # sudah berisi 6 istilah
        sekarang.from_json(self.path)       # harus diganti total isi file
        self.assertEqual(len(sekarang), 1)
        self.assertEqual([k for k, _ in sekarang.inorder()], ["Lama"])

    def test_muat_kamus_kosong(self):
        GlossaryBST().to_json(self.path)    # simpan kamus kosong
        dimuat = _kamus_contoh()
        dimuat.from_json(self.path)
        self.assertEqual(len(dimuat), 0)
        self.assertEqual(dimuat.inorder(), [])


class TestRenderDanHeight(unittest.TestCase):
    """Visualisasi pohon (render) dan tinggi pohon (height)."""

    def test_height_kamus_kosong_nol(self):
        self.assertEqual(GlossaryBST().height(), 0)

    def test_height_satu_node(self):
        kamus = GlossaryBST()
        kamus.insert("Heap", "x")
        self.assertEqual(kamus.height(), 1)

    def test_height_pohon_contoh(self):
        # Jalur terpanjang: Heap -> Array -> BST -> Graph = 4 simpul.
        self.assertEqual(_kamus_contoh().height(), 4)

    def test_height_pohon_miring_sama_dengan_jumlah_node(self):
        # Memasukkan kata yang sudah terurut membuat pohon "miring" seperti
        # linked list: tinggi = jumlah node. Ini poin keterbatasan BST.
        kamus = GlossaryBST()
        for kata in ["A", "B", "C", "D", "E"]:
            kamus.insert(kata, "x")
        self.assertEqual(kamus.height(), 5)

    def test_render_kamus_kosong_ada_keterangan(self):
        teks = GlossaryBST().render()
        self.assertIn("kosong", teks.lower())

    def test_render_memuat_semua_kata(self):
        kamus = _kamus_contoh()
        teks = kamus.render()
        for kata in ["Heap", "Array", "Queue", "BST", "Stack", "Graph"]:
            self.assertIn(kata, teks)
        # Pohon dengan 6 node harus tergambar dalam beberapa baris.
        self.assertGreaterEqual(len(teks.splitlines()), 6)


if __name__ == "__main__":
    unittest.main(verbosity=2)
