#!/usr/bin/env python3
"""Main application window for the tidyfiles GUI."""

import sys
from pathlib import Path

from PyQt6 import QtGui
from PyQt6.QtWidgets import QApplication, QFileDialog, QMainWindow, QMessageBox

import tidyfiles.ui.mainWindow
from tidyfiles.dialogs import show_filesystem_error
from tidyfiles.dry_run import starter as dry_run_starter
from tidyfiles.organizer import logger, organizer, preview


class App(QMainWindow):
    """Main application window."""

    def __init__(self) -> None:
        """Set up the UI and wire up signal handlers."""
        super().__init__()

        self.ui = tidyfiles.ui.mainWindow.UIMainWindow()
        self.ui.setupUi(self)

        self.ui.browseButton.clicked.connect(self.browse)
        self.ui.dryRunCheckBox.clicked.connect(self.dry_run_function)
        self.ui.organizeButton.clicked.connect(self.organize)

    def browse(self) -> None:
        """Prompt the user to pick a folder and show it in the path input."""
        local_data = QFileDialog.getExistingDirectory(self, "Select a Folder", "")
        if not local_data:
            self.ui.pathInput.setText("Empty")
            return
        self.ui.pathInput.setText(local_data)

    def dry_run_function(self) -> None:
        """Toggle the organize button label based on the dry-run checkbox."""
        if self.ui.dryRunCheckBox.isChecked():
            self.ui.organizeButton.setText("Go to Preview")
        else:
            self.ui.organizeButton.setText("Organize Folder")

    def organize(self) -> None:
        """Organize (or preview) the files in the selected folder."""
        path = Path(self.ui.pathInput.text())
        local_data = self.ui.pathInput.text()
        if not local_data:
            QMessageBox.warning(self, "Warning", "Please Enter a Correct Path or Folder!")
            return

        if self.ui.dryRunCheckBox.isChecked():
            self.run_dry_run(local_data)
            return

        try:
            result = organizer(path)
        except OSError as error:
            logger.exception("Filesystem error while organizing %s", path)
            show_filesystem_error(self, error)
            return

        if result.success:
            QMessageBox.information(
                self,
                "Completed",
                f"""Operation completed successfully

            Total files: {result.total}
            Moved files: {result.moved}""",
            )
            logger.info(
                "Operation completed: Total files: %d, Moved files: %d",
                result.total,
                result.moved,
            )
        else:
            QMessageBox.critical(
                self,
                "Failed",
                f"""Operation failed

            # Unmoved/Failed files: {result.failed}
            Total files: {result.total}
            Moved files: {result.moved}""",
            )
            logger.error(
                "Operation failed. Total files: %d, Not moved: %d, Moved successfully: %d",
                result.total,
                result.failed,
                result.moved,
            )

    def run_dry_run(self, path: str) -> None:
        """Run the dry-run preview and hand it off to the dry-run starter."""
        raw_path = self.ui.pathInput.text()
        operation, path_validation_test = preview(input_path=raw_path)
        if not path_validation_test:
            QMessageBox.critical(self, "Error", "The given path does not exist or is invalid")
            return
        dry_run_starter(operation, organizer, path, logger)


if __name__ == "__main__":
    if getattr(sys, "frozen", False):
        base_dir = Path(sys.executable).parent
    else:
        base_dir = Path(__file__).resolve().parent
    icon_path = base_dir / "Main.ico"
    app = QApplication(sys.argv)
    win = App()
    app.setWindowIcon(QtGui.QIcon(str(icon_path)))
    win.show()
    win.setWindowTitle("File Organizer")
    sys.exit(app.exec())
