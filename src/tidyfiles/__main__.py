import logging
import sys
from pathlib import Path

import Main_Window
from dry_run import starter as dry_run_starter
from organizer import organizer, preview
from platformdirs import user_log_dir
from PyQt6 import QtGui
from PyQt6.QtWidgets import QApplication, QFileDialog, QMainWindow, QMessageBox

log_path: Path = Path(user_log_dir("TidyFiles"))
log_path.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    filename=log_path / "main.log", # %LocalAppdata%\TidyFile\Tidyfile\Logs\main.log
    level=logging.DEBUG,  # Severity is DEBUG
    format="%(levelname)s: %(message)s",  # This is enough for information
)

logger: logging.Logger = logging.getLogger(name=__name__)

class App(QMainWindow):
    def __init__(self) -> None:
        super().__init__()

        self.ui = Main_Window.Ui_MainWindow()
        self.ui.setupUi(self)

        self.ui.browseButton.clicked.connect(self.browse)
        self.ui.dryRunCheckBox.clicked.connect(self.dry_run_function)
        self.ui.organizeButton.clicked.connect(self.organize)

    def browse(self) -> None:
        local_data = QFileDialog.getExistingDirectory(self, "Select a Folder", "")
        if not local_data:
            self.ui.pathInput.setText('Empty')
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
            QMessageBox.warning(self, 'Warning', 'Please Enter a Correct Path or Folder!')
            return
        elif self.ui.dryRunCheckBox.isChecked():
            self.run_dry_run(local_data)
            return
        else:
            try:
                result = organizer(path)
            
            except OSError as error:
                logger.exception("Filesystem error while organizing %s", path)
                QMessageBox.critical(self, 'Filesystem error', f"Could not access or modify the selected directory.\n\n{error}")
                return
            
            if result.success:
                QMessageBox.information(self, "Completed", f"""Operation completed successfully
            
            Total files: {result.total}
            Moved files: {result.moved}""")
                logger.info(f"""operation succesfully!
                Total files: {result.total}
                Moved files: {result.moved}"""
                )
            else:
                QMessageBox.critical(self, "Failed", f"""Operation failed
            
            # Unmoved/Failed files: {result.failed}
            Total files: {result.total}
            Moved files: {result.moved}""")
                logger.error("operation failed!")

    def run_dry_run(self, path):
        raw_path = self.ui.pathInput.text()
        operation, path_validation_test = preview(input_path=raw_path)
        if not path_validation_test:
            QMessageBox.critical(self, "Error", "The given path does not exist or is invalid")
            return
        dry_run_starter(operation, organizer, path, logger)     

if __name__ == "__main__":
    if getattr(sys, 'frozen', False):
        base_dir = Path(sys.executable).parent
    else:
        base_dir = Path(__file__).resolve().parent
    icon_path = base_dir / 'Main.ico'
    app = QApplication(sys.argv)
    win = App()
    app.setWindowIcon(QtGui.QIcon(str(icon_path)))
    win.show() # type: ignore
    win.setWindowTitle("File Organizer")
    sys.exit(app.exec())