import sys
import json

from pathlib import Path
from PySide6.QtCore import Qt, QEvent
from PySide6.QtWidgets import (
	QApplication, 
	QWidget,
	QPushButton,
	QLabel,
	QVBoxLayout,
	QGridLayout,
	QSizePolicy,
	QStackedWidget,
	QHBoxLayout,
)
from command_client import CommandClient

BASE_URL = "http://127.0.0.1:8000"   # change to the Windows PC's IP later

config_path = Path(__file__).parent / "config" / "buttons.json"

with open(config_path, "r") as config_file:
    config = json.load(config_file)

# Swipe-enabled page container

class SwipeStackedWidget(QStackedWidget):
    def __init__(self):
        super().__init__()
        self.swipe_start = None

    def eventFilter(self, watched, event):
        if event.type() == QEvent.Type.MouseButtonPress:
            self.swipe_start = event.globalPosition().toPoint()

        elif event.type() == QEvent.Type.MouseButtonRelease:
            if self.swipe_start is not None:
                swipe_end = event.globalPosition().toPoint()
                distance = swipe_end.x() - self.swipe_start.x()

                if abs(distance) > 100:
                    if distance < 0:
                        self.setCurrentIndex(
                            min(self.currentIndex() + 1, self.count() - 1)
                        )
                    else:
                        self.setCurrentIndex(
                            max(self.currentIndex() - 1, 0)
                        )

                self.swipe_start = None

        return super().eventFilter(watched, event)
    
# Main window

app = QApplication(sys.argv)

client = CommandClient(BASE_URL)
client.finished.connect(
    lambda endpoint, ok, msg: print(f"{endpoint}: {'OK' if ok else 'FAILED'} ({msg})")
)

window = QWidget()
window.setWindowTitle("PiDeck")

main_layout = QVBoxLayout()
main_layout.setContentsMargins(15, 15, 15, 15)
main_layout.setSpacing(10)

window.setLayout(main_layout)

# Header

header = QLabel("PiDeck")

header.setSizePolicy(
    QSizePolicy.Policy.Preferred,
    QSizePolicy.Policy.Fixed
)

header.setStyleSheet("""
    font-size: 28px;
    font-weight: bold;
    color: white;
""")

main_layout.addWidget(header)

# Pages

pages = SwipeStackedWidget()

columns = config["columns"]

def make_handler(method, endpoint):
    def handler():
        client.send(method, endpoint)
    return handler

for page_config in config["pages"]:
    page = QWidget()
    page_layout = QGridLayout()

    page_layout.setSpacing(12)

    for index, button_config in enumerate(page_config["buttons"]):
        button = QPushButton(button_config["label"])
        button.clicked.connect(
            make_handler(button_config["method"], button_config["endpoint"])
        )
        button.setMinimumSize(100, 100)

        button.setStyleSheet("""
            QPushButton {
                background-color: #292d36;
                color: white;
                font-size: 18px;
                border: 2px solid #424754;
                border-radius: 12px;
            }

            QPushButton:pressed {
                background-color: #454e60;
                border: 2px solid #69758a;
            }
        """)

        row = index // columns
        column = index % columns

        page_layout.addWidget(button, row, column)

    page.setLayout(page_layout)
    page.installEventFilter(pages)
    for child in page.findChildren(QWidget):
        child.installEventFilter(pages)
    
    pages.addWidget(page)

main_layout.addWidget(pages)

# page indicators

indicator_layout = QHBoxLayout()
indicator_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

main_layout.addLayout(indicator_layout)

indicator_buttons = []
for index in range(pages.count()):
    indicator = QPushButton()
    indicator.setFixedSize(12,12)
    
    indicator.setStyleSheet("""
        QPushButton {
            background-color: #69758a;
            border: none;
            border-radius: 6px;
        }
    """)
    
    indicator.clicked.connect(
        lambda checked=False, i=index: pages.setCurrentIndex(i)
    )
    
    indicator_layout.addWidget(indicator)
    indicator_buttons.append(indicator)

# Update page indicators

def update_indicators(current_index):
    for index, indicator in enumerate(indicator_buttons):
        if index == current_index:
            indicator.setStyleSheet("""
                background-color: #ffffff;
                border: none;
                border-radius: 6px;
            """)
        else:
            indicator.setStyleSheet("""
                background-color: #69758a;
                border: none;
                border-radius: 6px;
            """)
            
pages.currentChanged.connect(update_indicators)
update_indicators(pages.currentIndex())

# Window styling and launch

window.setStyleSheet("""
    QWidget {
        background-color: #171a21;
    }
""")

window.showFullScreen()

sys.exit(app.exec())