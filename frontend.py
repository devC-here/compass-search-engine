from PyQt6.QtWidgets import QApplication, QMainWindow
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtCore import QUrl, QTimer
import os
import sys

class CompassApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("COMPASS Browser")
        self.setGeometry(100, 100, 1300, 850)

        self.web = QWebEngineView()
        html_path = os.path.abspath("frontend/index.html")
        self.web.setUrl(QUrl.fromLocalFile(html_path))
        self.setCentralWidget(self.web)

        # Optional: auto reload every few seconds (for development)
        # self.start_auto_reload()

    def start_auto_reload(self):
        self.timer = QTimer()
        self.timer.timeout.connect(self.web.reload)
        self.timer.start(3000)  # reload every 3 sec for live edit

if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = CompassApp()
    win.show()
    sys.exit(app.exec())
