from datetime import date

BEKLIYOR, TAMAMLANDI = "Bekliyor", "Tamamlandı"


class Gorev:
    """Bir projeye ait alt görev."""

    def __init__(self, ad, proje_id, durum=BEKLIYOR, id=None):
        self.id, self.proje_id = id, proje_id
        self.ad, self.durum = ad.strip(), durum

    def dogrula(self):
        if len(self.ad) < 3:
            raise ValueError("Görev adı en az 3 karakter olmalıdır.")
        if self.durum not in (BEKLIYOR, TAMAMLANDI):
            raise ValueError("Geçersiz görev durumu.")

    def durum_degistir(self):
        self.durum = TAMAMLANDI if self.durum == BEKLIYOR else BEKLIYOR


class Proje:
    """Proje bilgileri ve iş kuralları."""

    def __init__(self, ad, aciklama, baslangic, bitis, id=None,
                 toplam=0, tamamlanan=0):
        self.id = id
        self.ad, self.aciklama = ad.strip(), aciklama.strip()
        self.baslangic, self.bitis = baslangic, bitis  # YYYY-AA-GG
        self.toplam, self.tamamlanan = toplam, tamamlanan

    def dogrula(self):
        if len(self.ad) < 3:
            raise ValueError("Proje adı en az 3 karakter olmalıdır.")
        if date.fromisoformat(self.bitis) < date.fromisoformat(self.baslangic):
            raise ValueError("Bitiş tarihi başlangıç tarihinden önce olamaz.")

    @property
    def yuzde(self):
        return round(100 * self.tamamlanan / self.toplam) if self.toplam else 0

    @property
    def durum(self):
        done = self.toplam and self.tamamlanan == self.toplam
        return TAMAMLANDI if done else "Devam Ediyor"

    @property
    def gecikmis(self):
        return self.durum != TAMAMLANDI and date.fromisoformat(self.bitis) < date.today()
