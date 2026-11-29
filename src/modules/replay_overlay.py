import ctypes

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import (
    QWidget, QLabel, QPushButton,
    QVBoxLayout, QHBoxLayout
)


class ReplayOverlay(QWidget):
    selected = Signal(int)

    def __init__(self):
        super().__init__()

        self.setWindowFlags(
            Qt.WindowType.Tool |
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint
        )

        self.setFixedSize(560, 290)
        self.setObjectName("replayOverlay")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

        self.build_ui()

    def build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(14)

        header = QHBoxLayout()
        brand = QLabel("L Desktop")
        brand.setObjectName("brand")

        close = QPushButton("X")
        close.setFixedSize(28, 28)
        close.clicked.connect(self.hide)

        header.addWidget(brand)
        header.addStretch()
        header.addWidget(close)
        layout.addLayout(header)

        title = QLabel("Salvar replay")
        title.setObjectName("title")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        self.status = QLabel("Replay Buffer ativo")
        self.status.setObjectName("status")
        self.status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.status)

        options = QHBoxLayout()
        options.setSpacing(10)

        self.buttons = []

        for duration, label, key in (
            (60, "1 min", "1"),
            (30, "30 seg", "2"),
            (300, "5 min", "3"),
        ):
            button = QPushButton(f"{label}\n\nSalvar replay  [{key}]")
            button.setMinimumHeight(94)
            button.setObjectName(
                "primary" if duration == 30 else "option"
            )
            button.clicked.connect(
                lambda checked=False, d=duration: self.choose(d)
            )
            options.addWidget(button)
            self.buttons.append(button)

        layout.addLayout(options)

        footer = QLabel("ESC para fechar")
        footer.setObjectName("footer")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(footer)

        self.setStyleSheet("""
            QWidget#replayOverlay {
                background: #101018;
                border: 1px solid #39394B;
                border-radius: 16px;
            }
            QLabel {
                color: #FFFFFF;
                font-family: Segoe UI;
                border: none;
            }
            QLabel#brand {
                font-size: 14px;
                font-weight: 600;
            }
            QLabel#title {
                font-size: 22px;
                font-weight: 700;
            }
            QLabel#status {
                color: #70D9A5;
                font-size: 12px;
            }
            QLabel#footer {
                color: #9090A5;
                font-size: 11px;
            }
            QPushButton {
                background: #232332;
                color: white;
                border: none;
                border-radius: 10px;
                font-family: Segoe UI;
            }
            QPushButton#option, QPushButton#primary {
                font-size: 15px;
                font-weight: 600;
            }
            QPushButton#primary {
                background: #7657E8;
            }
            QPushButton:hover {
                background: #504579;
            }
            QPushButton:disabled {
                background: #191923;
                color: #666677;
            }
        """)

    def choose(self, duration):
        if not self.buttons[0].isEnabled():
            return
        self.hide()
        self.selected.emit(duration)

    def keyPressEvent(self, event):
        key = event.key()

        if key == Qt.Key.Key_Escape:
            self.hide()
            return

        durations = {
            Qt.Key.Key_1: 60,
            Qt.Key.Key_2: 30,
            Qt.Key.Key_3: 300,
        }

        if key in durations:
            self.choose(durations[key])
            return

        super().keyPressEvent(event)

    def open_overlay(self, running, available, shortcut):
        self.status.setText(
            f"Buffer ativo - {available // 60:02d}:{available % 60:02d} disponivel"
            if running else "Replay Buffer inativo"
        )

        for button in self.buttons:
            button.setEnabled(running and available > 0)

        screen = QGuiApplication.primaryScreen()

        if screen:
            area = screen.geometry()
            self.move(
                area.center().x() - self.width() // 2,
                area.center().y() - self.height() // 2,
            )

        self.show()

        try:
            ctypes.windll.user32.SetWindowDisplayAffinity(
                int(self.winId()), 0x11
            )
        except Exception:
            pass

        self.raise_()
        self.activateWindow()
        self.setFocus()