import sqlite3

from models import Gorev, Proje


def kucuk(metin):
    """Türkçe İ/I harflerine uygun küçük harf dönüşümü."""
    return metin.replace("İ", "i").replace("I", "ı").lower()


class VeritabaniYoneticisi:
    """SQLite bağlantısı ve CRUD işlemleri."""

    def __init__(self, yol):
        self.yol = str(yol)
        self.db = sqlite3.connect(self.yol)
        self.db.execute("PRAGMA foreign_keys = ON")
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS projeler(
                id INTEGER PRIMARY KEY AUTOINCREMENT, ad TEXT NOT NULL,
                aciklama TEXT, baslangic TEXT NOT NULL, bitis TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS gorevler(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                proje_id INTEGER NOT NULL REFERENCES projeler(id) ON DELETE CASCADE,
                ad TEXT NOT NULL, durum TEXT NOT NULL);
        """)

    def calistir(self, sql, *degerler):
        with self.db:  # hata olursa geri alınır
            return self.db.execute(sql, degerler)

    def projeler(self, arama="", filtre="Tümü"):
        satirlar = self.calistir("""
            SELECT p.ad, p.aciklama, p.baslangic, p.bitis, p.id,
                   COUNT(g.id), COALESCE(SUM(g.durum='Tamamlandı'), 0)
            FROM projeler p LEFT JOIN gorevler g ON g.proje_id = p.id
            GROUP BY p.id ORDER BY p.id DESC""")
        liste = [Proje(*s) for s in satirlar]
        liste = [p for p in liste if kucuk(arama.strip()) in kucuk(p.ad)]
        if filtre == "Gecikmiş":
            return [p for p in liste if p.gecikmis]
        return [p for p in liste if filtre in ("Tümü", p.durum)]

    def proje_kaydet(self, p):
        p.dogrula()
        if any(kucuk(x.ad) == kucuk(p.ad) and x.id != p.id for x in self.projeler()):
            raise ValueError("Bu adda bir proje zaten var.")
        veri = (p.ad, p.aciklama, p.baslangic, p.bitis)
        if p.id is None:
            p.id = self.calistir("INSERT INTO projeler(ad,aciklama,baslangic,bitis)"
                                 " VALUES(?,?,?,?)", *veri).lastrowid
        else:
            self.calistir("UPDATE projeler SET ad=?,aciklama=?,baslangic=?,bitis=?"
                          " WHERE id=?", *veri, p.id)

    def proje_sil(self, id):
        self.calistir("DELETE FROM projeler WHERE id=?", id)

    def gorevler(self, proje_id):
        satirlar = self.calistir("SELECT ad,proje_id,durum,id FROM gorevler"
                                 " WHERE proje_id=? ORDER BY id", proje_id)
        return [Gorev(*s) for s in satirlar]

    def gorev_kaydet(self, g):
        g.dogrula()
        if g.id is None:
            g.id = self.calistir("INSERT INTO gorevler(proje_id,ad,durum) VALUES(?,?,?)",
                                 g.proje_id, g.ad, g.durum).lastrowid
        else:
            self.calistir("UPDATE gorevler SET ad=?,durum=? WHERE id=?", g.ad, g.durum, g.id)

    def gorev_sil(self, id):
        self.calistir("DELETE FROM gorevler WHERE id=?", id)

    def yedekle(self, hedef):
        kopya = sqlite3.connect(hedef)
        self.db.backup(kopya)
        kopya.close()
