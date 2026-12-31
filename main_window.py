import os
import sqlite3

os.environ["QT_API"] = "pyside6"  # matplotlib PySide6 kullansın

import matplotlib
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QAbstractItemView, QFileDialog, QHeaderView,
                             QMainWindow, QMessageBox, QTableWidgetItem)

from dialogs import GorevDialog, ProjeDialog
from ui_loader import ui_yukle

matplotlib.rcParams["font.size"] = 8
SUTUNLAR = ["Proje", "Başlangıç", "Bitiş", "Görev", "İlerleme", "Durum"]


def tarih(t):
    return ".".join(reversed(t.split("-")))


class AnaPencere(QMainWindow):
    def __init__(self, db):
        super().__init__()
        ui_yukle("main_window.ui", self)
        self.db = db
        self.sidebar.setFixedWidth(210)
        for t in (self.homeTable, self.projectTable):
            self.tablo_ayarla(t, SUTUNLAR)
        self.tablo_ayarla(self.taskTable, ["Görev", "Durum"])
        self.filter.addItems(["Tümü", "Devam Ediyor", "Tamamlandı", "Gecikmiş"])
        self.figure = Figure()
        self.canvas = FigureCanvasQTAgg(self.figure)
        self.chartBox.layout().addWidget(self.canvas)
        self.dbPath.setText("Veritabanı: " + db.yol)

        nav = [self.navHome, self.navProjects, self.navTasks,
               self.navReport, self.navSettings]
        for i, buton in enumerate(nav):
            buton.clicked.connect(lambda *_, i=i: self.sayfa_ac(i))
        self.search.textChanged.connect(self.yenile)
        self.filter.currentTextChanged.connect(self.yenile)
        self.projectCombo.currentIndexChanged.connect(self.gorevleri_goster)
        self.addProject.clicked.connect(lambda: self.proje_penceresi())
        self.editProject.clicked.connect(self.proje_duzenle)
        self.delProject.clicked.connect(self.proje_sil)
        self.openTasks.clicked.connect(self.gorevlere_git)
        self.projectTable.doubleClicked.connect(self.gorevlere_git)
        self.addTask.clicked.connect(lambda: self.gorev_penceresi())
        self.editTask.clicked.connect(self.gorev_duzenle)
        self.delTask.clicked.connect(self.gorev_sil)
        self.toggleTask.clicked.connect(self.durum_degistir)
        self.backup.clicked.connect(self.yedekle)
        self.sayfa_ac(0)

    def tablo_ayarla(self, tablo, basliklar):
        tablo.setColumnCount(len(basliklar))
        tablo.setHorizontalHeaderLabels(basliklar)
        tablo.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        tablo.verticalHeader().hide()
        tablo.verticalHeader().setDefaultSectionSize(42)
        tablo.setShowGrid(False)
        tablo.setAlternatingRowColors(True)
        tablo.setSelectionBehavior(QAbstractItemView.SelectRows)
        tablo.setSelectionMode(QAbstractItemView.SingleSelection)
        tablo.setEditTriggers(QAbstractItemView.NoEditTriggers)

    def doldur(self, tablo, satirlar):
        """satirlar: (nesne, [hücreler]) listesi. Nesne ilk hücrede saklanır."""
        tablo.setRowCount(len(satirlar))
        for r, (nesne, hucreler) in enumerate(satirlar):
            for c, deger in enumerate(hucreler):
                hucre = QTableWidgetItem(str(deger))
                hucre.setData(Qt.ItemDataRole.UserRole, nesne)
                tablo.setItem(r, c, hucre)
        tablo.clearSelection()
        tablo.setCurrentCell(-1, -1)

    def secili(self, tablo):
        satirlar = tablo.selectionModel().selectedRows()
        if not satirlar:
            QMessageBox.warning(self, "Seçim yok", "Lütfen tablodan bir satır seçin.")
            return None
        return tablo.item(satirlar[0].row(), 0).data(Qt.ItemDataRole.UserRole)

    def satir(self, p):
        return p, [p.ad, tarih(p.baslangic), tarih(p.bitis),
                   f"{p.tamamlanan}/{p.toplam}", f"%{p.yuzde}",
                   "Gecikmiş" if p.gecikmis else p.durum]

    def sayfa_ac(self, i):
        self.stack.setCurrentIndex(i)
        [self.navHome, self.navProjects, self.navTasks,
         self.navReport, self.navSettings][i].setChecked(True)
        self.yenile()

    def yenile(self):
        tumu = self.db.projeler()
        biten = sum(p.durum == "Tamamlandı" for p in tumu)
        bekleyen = sum(p.toplam - p.tamamlanan for p in tumu)
        self.total.setText(str(len(tumu)))
        self.done.setText(str(biten))
        self.active.setText(str(len(tumu) - biten))
        self.pending.setText(str(bekleyen))
        self.doldur(self.homeTable, [self.satir(p) for p in tumu[:8]])
        self.doldur(self.projectTable, [self.satir(p) for p in self.db.projeler(
            self.search.text(), self.filter.currentText())])

        onceki = self.projectCombo.currentData()
        self.projectCombo.blockSignals(True)
        self.projectCombo.clear()
        for p in tumu:
            self.projectCombo.addItem(p.ad, p.id)
        self.projectCombo.setCurrentIndex(max(self.projectCombo.findData(onceki), 0))
        self.projectCombo.blockSignals(False)
        self.gorevleri_goster()

        ort = round(sum(p.yuzde for p in tumu) / len(tumu)) if tumu else 0
        self.stats.setText(
            f"Ortalama ilerleme: %{ort}   |   Gecikmiş proje: "
            f"{sum(p.gecikmis for p in tumu)}   |   Bekleyen görev: {bekleyen}")
        self.grafik_ciz(tumu)

    def grafik_ciz(self, projeler):
        self.figure.clear()
        if not projeler:
            self.figure.text(.5, .5, "Henüz proje yok.", ha="center")
        else:
            sol, sag = self.figure.subplots(1, 2, gridspec_kw={"width_ratios": [3, 2]})
            son = projeler[:10]
            y = range(len(son))
            cubuk = sol.barh(y, [p.yuzde for p in son], color="#2f6bff")
            sol.set_yticks(list(y))
            sol.set_yticklabels([p.ad[:18] for p in son])
            sol.invert_yaxis()
            sol.spines[["top", "right", "bottom"]].set_visible(False)
            sol.set_xticks([])
            sol.set_xlim(0, 115)
            sol.bar_label(cubuk, labels=[f"%{p.yuzde}" for p in son], padding=3)
            sol.set_title("Proje ilerlemesi (son 10)")
            biten = sum(p.tamamlanan for p in projeler)
            kalan = sum(p.toplam for p in projeler) - biten
            if biten + kalan:
                dilimler = [d for d in ((biten, "Tamamlandı", "#16a37b"),
                                        (kalan, "Bekliyor", "#b8c7e6")) if d[0]]
                adet, etiket, renk = zip(*dilimler)
                sag.pie(adet, labels=etiket, colors=renk, autopct="%1.0f%%",
                        pctdistance=.6)
            else:
                sag.axis("off")
                sag.text(.5, .5, "Henüz görev yok.", ha="center")
            sag.set_title("Görev durumu")
            self.figure.tight_layout()
        self.canvas.draw()

    def proje_penceresi(self, proje=None):
        if ProjeDialog(self, self.db, proje).exec():
            self.yenile()
            QMessageBox.information(self, "Başarılı", "Proje kaydedildi.")

    def proje_duzenle(self):
        p = self.secili(self.projectTable)
        if p:
            self.proje_penceresi(p)

    def onayla(self, soru):
        return QMessageBox.question(self, "Onay", soru) == QMessageBox.StandardButton.Yes

    def sil(self, islem, id):
        try:
            islem(id)
        except sqlite3.Error as hata:
            QMessageBox.critical(self, "Hata", str(hata))
        else:
            self.yenile()
            QMessageBox.information(self, "Başarılı", "Kayıt silindi.")

    def proje_sil(self):
        p = self.secili(self.projectTable)
        if p and self.onayla(f"'{p.ad}' ve tüm görevleri silinsin mi?"):
            self.sil(self.db.proje_sil, p.id)

    def gorevlere_git(self):
        p = self.secili(self.projectTable)
        if p:
            self.sayfa_ac(2)
            self.projectCombo.setCurrentIndex(self.projectCombo.findData(p.id))

    def gorevleri_goster(self):
        pid = self.projectCombo.currentData()
        gorevler = self.db.gorevler(pid) if pid else []
        self.doldur(self.taskTable, [(g, [g.ad, g.durum]) for g in gorevler])
        biten = sum(g.durum == "Tamamlandı" for g in gorevler)
        self.progress.setValue(round(100 * biten / len(gorevler)) if gorevler else 0)

    def gorev_penceresi(self, gorev=None):
        pid = self.projectCombo.currentData()
        if not pid:
            QMessageBox.warning(self, "Proje yok", "Önce bir proje ekleyin.")
        elif GorevDialog(self, self.db, pid, gorev).exec():
            self.yenile()
            QMessageBox.information(self, "Başarılı", "Görev kaydedildi.")

    def gorev_duzenle(self):
        g = self.secili(self.taskTable)
        if g:
            self.gorev_penceresi(g)

    def gorev_sil(self):
        g = self.secili(self.taskTable)
        if g and self.onayla(f"'{g.ad}' görevi silinsin mi?"):
            self.sil(self.db.gorev_sil, g.id)

    def durum_degistir(self):
        g = self.secili(self.taskTable)
        if g:
            g.durum_degistir()
            try:
                self.db.gorev_kaydet(g)
            except (ValueError, sqlite3.Error) as hata:
                QMessageBox.warning(self, "Hata", str(hata))
                return
            self.yenile()
            QMessageBox.information(self, "Başarılı", f"Görev durumu: {g.durum}")

    def yedekle(self):
        yol, _ = QFileDialog.getSaveFileName(self, "Yedekle", "yedek.db", "SQLite (*.db)")
        if not yol:
            return
        try:
            self.db.yedekle(yol)
            QMessageBox.information(self, "Başarılı", "Yedek kaydedildi.")
        except sqlite3.Error as hata:
            QMessageBox.critical(self, "Hata", str(hata))
