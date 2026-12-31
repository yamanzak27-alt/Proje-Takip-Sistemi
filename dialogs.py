import sqlite3
from PySide6.QtCore import QDate
from PySide6.QtWidgets import QDialog, QMessageBox

from models import BEKLIYOR, TAMAMLANDI, Gorev, Proje
from ui_loader import ui_yukle


class KayitDialog(QDialog):
    """Kaydet'e basınca doğrular; hata varsa pencere açık kalır."""

    def __init__(self, parent, db, ui_dosyasi):
        super().__init__(parent)
        ui_yukle(ui_dosyasi, self)
        self.db = db
        self.setMinimumWidth(400)
        self.ok.clicked.connect(self.kaydet)
        self.cancel.clicked.connect(self.reject)

    def kaydet(self):
        try:
            self.islem()
        except (ValueError, sqlite3.Error) as hata:
            QMessageBox.warning(self, "Hata", str(hata))
        else:
            self.accept()


class ProjeDialog(KayitDialog):
    def __init__(self, parent, db, proje=None):
        super().__init__(parent, db, "project_dialog.ui")
        self.proje = proje
        for kutu in (self.start, self.end):
            kutu.setDisplayFormat("dd.MM.yyyy")
            kutu.setDate(QDate.currentDate())
        if proje:
            self.name.setText(proje.ad)
            self.description.setPlainText(proje.aciklama)
            self.start.setDate(QDate.fromString(proje.baslangic, "yyyy-MM-dd"))
            self.end.setDate(QDate.fromString(proje.bitis, "yyyy-MM-dd"))

    def islem(self):
        self.db.proje_kaydet(Proje(
            self.name.text(), self.description.toPlainText(),
            self.start.date().toString("yyyy-MM-dd"),
            self.end.date().toString("yyyy-MM-dd"),
            id=self.proje.id if self.proje else None))


class GorevDialog(KayitDialog):
    def __init__(self, parent, db, proje_id, gorev=None):
        super().__init__(parent, db, "task_dialog.ui")
        self.proje_id, self.gorev = proje_id, gorev
        self.status.addItems([BEKLIYOR, TAMAMLANDI])
        if gorev:
            self.name.setText(gorev.ad)
            self.status.setCurrentText(gorev.durum)

    def islem(self):
        self.db.gorev_kaydet(Gorev(
            self.name.text(), self.proje_id, self.status.currentText(),
            self.gorev.id if self.gorev else None))
