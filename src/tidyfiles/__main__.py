import sys
from pathlib import Path

from PyQt6 import QtGui
from PyQt6.QtWidgets import QApplication, QFileDialog, QMainWindow, QMessageBox

import tidyfiles.ui.mainWindow
from tidyfiles.dry_run import starter as dry_run_starter
from tidyfiles.organizer import logger, organizer, preview


class App(QMainWindow):
    def __init__(self) -> None:
        super().__init__()

        self.ui = tidyfiles.ui.mainWindow.UIMainWindow()
        self.ui.setupUi(self)

        self.ui.browseButton.clicked.connect(self.browse)
        self.ui.dryRunCheckBox.clicked.connect(self.dry_run_function)
        self.ui.organizeButton.clicked.connect(self.organize)

    def browse(self) -> None:
        local_data = QFileDialog.getExistingDirectory(self, "Select a Folder", "")
        if not local_data:
            self.ui.pathInput.setText("Empty")
            return
        self.ui.pathInput.setText(local_data)

    def dry_run_function(self) -> None:
        if self.ui.dryRunCheckBox.isChecked():
            self.ui.organizeButton.setText("Go to Preview")
        else:
            self.ui.organizeButton.setText("Organize Folder")

    def organize(self) -> None:
        path = Path(self.ui.pathInput.text())
        local_data = self.ui.pathInput.text()
        if not local_data:
            QMessageBox.warning(self, "Warning", "Please Enter a Correct Path or Folder!")
            return
        elif self.ui.dryRunCheckBox.isChecked():
            self.run_dry_run(local_data)
            return
        else:
            try:
                result = organizer(path)

            except OSError as error:
                logger.exception("Filesystem error while organizing %s", path)
                QMessageBox.critical(
                    self,
                    "Filesystem error",
                    f"Could not access or modify the selected directory.\n\n{error}",
                )
                return

            if result.success:
                QMessageBox.information(
                    self,
                    "Completed",
                    f"""Operation completed successfully
            
            Total files: {result.total}
            Moved files: {result.moved}""",
                )
                logger.info(f"""operation succesfully!
                Total files: {result.total}
                Moved files: {result.moved}""")
            else:
                QMessageBox.critical(
                    self,
                    "Failed",
                    f"""Operation failed
            
            # Unmoved/Failed files: {result.failed}
            Total files: {result.total}
            Moved files: {result.moved}""",
                )
                logger.error("operation failed!")

    def run_dry_run(self, path):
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
