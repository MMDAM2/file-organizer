
import sys
from pathlib import Path

import Dry_Run_Window
from PyQt6 import QtGui
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QDialog,
    QLabel,
    QLayout,
    QMessageBox,
    QSizePolicy,
)


def starter(operation, organizer_function, path, logger):
    lop = []

    for name, dest in operation:
        lop.append(f"{name} -> {dest}")

    Main(lop, organizer_function, path, logger).exec()

class Main(QDialog):
    def __init__(self, operation, organizer_function, path, logger):
        super().__init__()

        # Set Varibales
        self.core_function = organizer_function
        self.global_path = path
        self.log = logger

        # Load UI
        self.ui = Dry_Run_Window.Ui_Dialog()
        self.ui.setupUi(self)

        # Load Icon
        if getattr(sys, 'frozen', False):
            base_dir = Path(sys.executable).parent
        else:
            base_dir = Path(__file__).resolve().parent
        icon_path = base_dir / 'Main.ico'
        self.setWindowIcon(QtGui.QIcon(str(icon_path)))

        # =====================================
        # Setting of ScrollArea
        # =====================================

        self.ui.scrollArea.setWidgetResizable(True)

        self.ui.scrollArea.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )

        self.ui.scrollArea.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        # Connect Widget to ScrollArea
        self.ui.scrollArea.setWidget(
            self.ui.scrollAreaWidgetContents
        )

        # =====================================
        # Setting Layout
        # =====================================

        self.ui.verticalLayout.setSizeConstraint(
            QLayout.SizeConstraint.SetMinimumSize
        )

        self.ui.verticalLayout.setAlignment(
            Qt.AlignmentFlag.AlignTop
        )

        # =====================================
        # Buttons
        # =====================================

        self.ui.buttonBack.clicked.connect(self.close)
        self.ui.buttonCon.clicked.connect(self.core)

        # =====================================
        # Show Items
        # =====================================

        for file in operation:
            label = QLabel(file)

            # Break Width for Long Texts
            label.setWordWrap(True)

            label.setSizePolicy(
                QSizePolicy.Policy.Expanding,
                QSizePolicy.Policy.Preferred
            )

            # Start Text of Up and Left
            label.setAlignment(
                Qt.AlignmentFlag.AlignLeft |
                Qt.AlignmentFlag.AlignTop
            )

            # Add to Layout
            self.ui.verticalLayout.addWidget(label)

    # =====================================
    # Core
    # =====================================

    def core(self):

        # Check Entered Path
        if not self.global_path:
            QMessageBox.warning(
                self,
                "Warning",
                "Please Enter a Correct Path or Folder!"
            )
            return

        # Convert str to Path
        raw_path = Path(self.global_path)

        try:
            result = self.core_function(raw_path)

        except OSError as error:
            self.log.exception(
                "Filesystem error while organizing %s",
                raw_path
            )

            QMessageBox.critical(
                self,
                "Filesystem error",
                f"Could not access or modify the selected directory.\n\n{error}"
            )
            return

        # =====================================
        # Core Result
        # =====================================

        if result.success:
            QMessageBox.information(
                self,
                "Completed",
                f"""Operation completed successfully

Total files: {result.total}
Moved files: {result.moved}"""
            )
            self.close()

            self.log.info(f"""operation succesfully!
            Total files: {result.total}
            Moved files: {result.moved}"""
            )

        else:
            QMessageBox.critical(
                self,
                "Failed",
                f"""Operation failed

Unmoved/Failed files: {result.failed}
Total files: {result.total}
Moved files: {result.moved}"""
            )
            self.log.error("operation failed!")
            self.close()
