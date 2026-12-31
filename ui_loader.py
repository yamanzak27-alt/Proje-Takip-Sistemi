from pathlib import Path

from PySide6.QtCore import QFile, QMetaObject, QObject
from PySide6.QtUiTools import QUiLoader

UI = Path(__file__).parent / "ui"


class _Yukleyici(QUiLoader):
    """.ui dosyasını var olan pencerenin içine yükler."""

    def __init__(self, pencere):
        super().__init__()
        self.pencere = pencere

    def createWidget(self, sinif, parent=None, ad=""):
        if parent is None:  # en dıştaki widget: pencerenin kendisi
            return self.pencere
        return super().createWidget(sinif, parent, ad)


def ui_yukle(dosya, pencere):
    f = QFile(str(UI / dosya))
    if not f.open(QFile.ReadOnly):
        raise FileNotFoundError(f"Arayüz dosyası açılamadı: {dosya}")
    yukleyici = _Yukleyici(pencere)
    sonuc = yukleyici.load(f)
    f.close()
    if sonuc is None:
        raise RuntimeError(yukleyici.errorString())
    # widget'lara self.ad şeklinde erişebilmek için
    for nesne in pencere.findChildren(QObject):
        if nesne.objectName():
            setattr(pencere, nesne.objectName(), nesne)
    QMetaObject.connectSlotsByName(pencere)
