"""Shared dialog helpers for the tidyfiles GUI."""

from PyQt6.QtWidgets import QMessageBox, QWidget


def show_filesystem_error(parent: QWidget, error: OSError) -> None:
    """Display a standard filesystem error dialog."""
    QMessageBox.critical(
        parent,
        "Filesystem error",
        f"Could not access or modify the selected directory.\n\n{error}",
    )
