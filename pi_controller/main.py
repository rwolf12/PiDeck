import sys
import json

from pathlib import Path
from PySide6.QtWidgets import (
	QApplication, 
	QWidget,
	QPushButton,
	QLabel,
	QVBoxLayout,
	QGridLayout,
	QSizePolicy,
	QStackedWidget
)

config_path = Path(__file__).parent / "config" / "buttons.json"

with open(config_path, "r") as config_file:
    config = json.load(config_file)

app = QApplication(sys.argv)

window = QWidget()
window.setWindowTitle("PiDeck")

main_layout = QVBoxLayout()
main_layout.setContentsMargins(15, 15, 15, 15)
main_layout.setSpacing(10)
window.setLayout(main_layout)

pages = QStackedWidget()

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

page1 = QWidget()
page1_layout = QVBoxLayout()
page1.setLayout(page1_layout)
page2 = QWidget()
page2_layout = QVBoxLayout()
page2.setLayout(page2_layout)
page2_label = QLabel("Page 2")
page2_layout.addWidget(page2_label)
back_button = QPushButton("Back to Page 1")
back_button.setMinimumHeight(40)

back_button.clicked.connect(
    lambda: pages.setCurrentIndex(0)
)

page2_layout.addWidget(back_button)
pages.addWidget(page1)
pages.addWidget(page2)
main_layout.addWidget(pages)

grid = QGridLayout()

grid.setSpacing(12)
columns = config["columns"]
buttons = config["pages"][0]["buttons"]

for index, button_config in enumerate(buttons):
	button = QPushButton(button_config["label"])
	button.setMinimumSize(100,100)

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

	grid.addWidget(button, row, column)

page1_layout.addWidget(header, 0)
page1_layout.addLayout(grid, 1)
next_page_button = QPushButton("Next Page")
next_page_button.setMinimumHeight(40)

next_page_button.clicked.connect(
    lambda: pages.setCurrentIndex(1)
)

page1_layout.addWidget(next_page_button)

window.setStyleSheet("""
	QWidget {
		background-color: #171a21;
	}
""")

window.showFullScreen()

sys.exit(app.exec())
