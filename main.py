import sys
from pathlib import Path

from PySide6.QtWidgets import QApplication

from database import VeritabaniYoneticisi
from main_window import AnaPencere

STIL = """
QWidget { font-family: 'Segoe UI'; font-size: 14px; color: #172033; }
QMainWindow, QDialog, QStackedWidget > QWidget { background: #f1f4f9; }
#sidebar { background: #0f1f3d; }
#sidebar QLabel { color: white; font-size: 21px; font-weight: bold; padding: 20px 10px; }
#sidebar QPushButton { background: transparent; color: #b9c6e0; text-align: left;
    padding: 14px 16px; border: none; border-radius: 8px; }
#sidebar QPushButton:hover { background: #1b3260; color: white; }
#sidebar QPushButton:checked { background: #2f6bff; color: white; font-weight: bold; }
QLabel[objectName^="h_"] { font-size: 26px; font-weight: bold; color: #0f1f3d; }
QFrame[objectName$="Card"] { background: white; border: none; border-radius: 12px;
    border-left: 5px solid #2f6bff; min-height: 90px; }
#activeCard { border-left-color: #f0a020; }
#doneCard { border-left-color: #16a37b; }
#pendingCard { border-left-color: #7c5cf0; }
QFrame[objectName$="Card"] QLabel { background: transparent; color: #66738c; }
QFrame[objectName$="Card"] QLabel#total, QFrame[objectName$="Card"] QLabel#active,
QFrame[objectName$="Card"] QLabel#done, QFrame[objectName$="Card"] QLabel#pending {
    font-size: 32px; font-weight: bold; color: #0f1f3d; }
QPushButton { background: #1e3a70; color: white; border: none; border-radius: 8px; padding: 10px 20px; }
QPushButton:hover { background: #2c4f94; }
#addProject, #addTask, #ok { background: #2f6bff; }
#delProject, #delTask { background: white; color: #c0392b; border: 1px solid #e5b4ae; }
#cancel { background: #8793aa; }
QLineEdit, QComboBox, QDateEdit, QPlainTextEdit { background: white;
    border: 1px solid #cdd6e6; border-radius: 8px; padding: 8px; }
QTableWidget { background: white; border: none; border-radius: 10px;
    alternate-background-color: #f7f9fd;
    selection-background-color: #dbe6ff; selection-color: #172033; }
QHeaderView::section { background: #1e3a70; color: white; border: none; padding: 12px; font-weight: bold; }
QProgressBar { border: none; background: #dde4f0; border-radius: 8px; text-align: center; }
QProgressBar::chunk { background: #2f6bff; border-radius: 8px; }
"""

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(STIL)
    db = VeritabaniYoneticisi(Path(__file__).parent / "projeler.db")
    pencere = AnaPencere(db)
    pencere.resize(1150, 700)
    pencere.show()
    sys.exit(app.exec())
