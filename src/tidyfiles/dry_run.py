"""Preview dialog for tidyfiles: show planned file moves before committing."""

import logging
import sys
from collections.abc import Callable, Iterable
from pathlib import Path
from typing import Protocol

from PyQt6 import QtGui
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QDialog,
    QLabel,
    QLayout,
    QMessageBox,
    QSizePolicy,
)

import tidyfiles.ui.dryRunWindow
from tidyfiles.dialogs import show_filesystem_error


class OrganizeResult(Protocol):  # pylint: disable=too-few-public-methods
    """Shape of the result object returned by the organizer function."""

    success: bool
    total: int
    moved: int
    failed: int


OrganizerFunction = Callable[[Path], OrganizeResult]


def starter(
    operation: list[tuple[str, Path]],
    organizer_function: OrganizerFunction,
    path: str,
    logger: logging.Logger,
) -> None:
    """Open the dry-run preview dialog for the given planned operations."""
    preview_lines: list[str] = []

    for name, dest in operation:
        preview_lines.append(f"{name} -> {dest}")

    Main(preview_lines, organizer_function, path, logger).exec()


class Main(QDialog):  # pylint: disable=too-few-public-methods
    """Preview dialog showing planned file moves before committing."""

    def __init__(
        self,
        operation: Iterable[str],
        organizer_function: OrganizerFunction,
        path: str,
        logger: logging.Logger,
    ) -> None:
        """Build the dialog UI and populate it with the preview lines."""
        super().__init__()

        # Set Variables
        self.core_function = organizer_function
        self.global_path = path
        self.log = logger

        # Load UI
        self.ui = tidyfiles.ui.dryRunWindow.UIDialog()
        self.ui.setupUi(self)

        # Load Icon
        if getattr(sys, "frozen", False):
            base_dir = Path(sys.executable).parent
        else:
            base_dir = Path(__file__).resolve().parent
        icon_path = base_dir / "Main.ico"
        self.setWindowIcon(QtGui.QIcon(str(icon_path)))

        # =====================================
        # Setting of ScrollArea
        # =====================================

        self.ui.scrollArea.setWidgetResizable(True)
        self.ui.scrollArea.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.ui.scrollArea.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.ui.scrollArea.setWidget(self.ui.scrollAreaWidgetContents)

        # =====================================
        # Setting Layout
        # =====================================

        self.ui.verticalLayout.setSizeConstraint(QLayout.SizeConstraint.SetMinimumSize)
        self.ui.verticalLayout.setAlignment(Qt.AlignmentFlag.AlignTop)

        # =====================================
        # Buttons
        # =====================================

        self.ui.buttonBack.clicked.connect(self.close)
        self.ui.buttonCon.clicked.connect(self.core)

        # =====================================
        # Show Items
        # =====================================

        for line in operation:
            label = QLabel(line)
            label.setWordWrap(True)
            label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
            label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
            self.ui.verticalLayout.addWidget(label)

    def core(self) -> None:
        """Run the organizer and report the outcome to the user."""
        if not self.global_path:
            QMessageBox.warning(self, "Warning", "Please Enter a Correct Path or Folder!")
            return

        raw_path = Path(self.global_path)

        try:
            result = self.core_function(raw_path)
        except OSError as error:
            self.log.exception("Filesystem error while organizing %s", raw_path)
            show_filesystem_error(self, error)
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
Moved files: {result.moved}""",
            )
            self.close()
            self.log.info(
                "Operation successful! Total files: %d, Moved files: %d",
                result.total,
                result.moved,
            )
        else:
            QMessageBox.critical(
                self,
                "Failed",
                f"""Operation failed

Unmoved/Failed files: {result.failed}
Total files: {result.total}
Moved files: {result.moved}""",
            )
            self.log.error("Operation failed!")
            self.close()
