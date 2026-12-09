"""Used by `main.py`"""

import logging
import shutil  # For moving the file
from dataclasses import dataclass
from logging.handlers import RotatingFileHandler
from pathlib import Path  # `os.path` is stupid, let's use pathlib instead

from platformdirs import user_log_dir

from tidyfiles.categories import EXTENSIONS
from tidyfiles.metadata import METADATA_FILE, add_category, create_metadata, get_categories


@dataclass
class OrganizeResult:
    """Results from an organization operation."""

    total: int
    moved: int
    failed: int
    success: bool


# Make a new log directory if not exists
log_path: Path = Path(user_log_dir("TidyFiles"))
log_path.mkdir(parents=True, exist_ok=True)

handler = RotatingFileHandler(
    filename=log_path / "TidyFiles.log", maxBytes=40960, backupCount=3, encoding="utf-8"
)

handler.setLevel(logging.DEBUG)

formatter = logging.Formatter(
    fmt="%(asctime)s | filename : %(filename)s | %(levelname)s: %(message)s", datefmt="%H-%M-%S"
)
handler.setFormatter(formatter)

# Get a log file with this file's own name
logger: logging.Logger = logging.getLogger(name=__name__)
logger.setLevel(logging.DEBUG)

logger.addHandler(handler)
logger.propagate = False


def find_files(path: Path, recurse: bool = False) -> list[tuple[Path, Path]]:
    """Find all organizable files in `path` paired with their destination folder.

    Args:
        path (Path): Directory to scan

    Returns:
        list[tuple[Path, Path]]: (file, destination_folder) pairs
    """

    files: list[tuple[Path, Path]] = []  # Initialize a empty list
    categories = get_categories(path)

    # cSpell: words itermethod

    iter_method = path.rglob("*") if recurse else path.iterdir()

    # Iterate over each item in the given directory
    for item in iter_method:
        # If the item is not a file, skip it
        if not item.is_file():
            continue

        # If the item is not a file, skip it
        if item.name == METADATA_FILE:
            continue

        if item.parent.name in categories:
            continue

        # Get the category name for the current item
        category = EXTENSIONS.get(item.suffix.lower(), "Other")

        # Include the item in the list
        files.append((item, path / category))

    # Return the resulting list
    return files


def organizer(path: str | Path, recurse: bool = False) -> OrganizeResult:
    """Organizes the given folder based on the filename's suffix (extension)

    Args:
        path (str | Path): Give a Path or a string depending on the usage

    Returns:
        `tuple[int, int, int, bool]`:
        Returns the total amount processed, moved files, failed files, and the success status
    """
    # __file__ is the script's directory
    folder: Path = Path(path).expanduser().resolve()

    # Check if the folder doesn't exist or isn't actually a directory (e.g. a file was given)
    # `is_dir()` covers both cases in one check, since it's False for both
    if not folder.is_dir():
        logger.debug(msg="Folder doesn't exist or isn't a directory, terminating...")
        return OrganizeResult(
            total=0,
            moved=0,
            failed=0,
            success=False,
        )

    create_metadata(folder)

    # Get the (file, destination) pairs from the shared finder function
    # This is the same logic `preview()` uses, so both stay in sync
    pairs: list[tuple[Path, Path]] = find_files(path=folder, recurse=recurse)

    # Total is just however many files were found and paired up
    total: int = len(pairs)

    # Initialize the amount of successfully moved files
    # and the amount that failed to move
    moved: int = 0
    failed: int = 0

    # Go through each (file, destination) pair and actually perform the move
    for item, destination in pairs:
        try:
            # Make the destination (a.k.a, the file category of the file extension)
            # If it exists, don't give a fuck about creating a folder and continue
            if not destination.exists():
                destination.mkdir()
                add_category(folder, destination.name)

            # Change the item location
            item_location: Path = destination / item.name

            # Make a counter for duplicate files,
            # The counter will be reinitialized after every iteration
            # So no worries about making a new variable each time
            counter: int = 1

            # If the current moving file already exists at the file destination
            # Change its name
            while item_location.exists():
                new_name: str = f"{item.stem} ({counter}){item.suffix}"
                logger.debug("Renamed %s to %s for conflict prevention", item.name, new_name)
                item_location: Path = destination / new_name
                counter += 1

            # Actually move the file
            # Catch any OS-level failure (permission denied, file locked, etc.)
            # so one bad file doesn't crash the whole batch
            shutil.move(src=item, dst=item_location)  # shutil.move(item, item_location)
        except OSError:
            logger.exception("An unexpected error happened: %s", path)
            failed += 1
            continue
        logger.info("Moved %s -> %s", item, item_location)

        # Now it's one moved file and processed after one iteration
        moved += 1

    # If no files were processed in the given directory
    # log it...
    if total == 0:
        logger.debug("No file has been moved.")

    # Success only if nothing failed along the way
    success: bool = failed == 0

    # Return and deconstruct in the main program
    return OrganizeResult(
        total=total,
        moved=moved,
        failed=failed,
        success=success,
    )


def preview(input_path: str) -> tuple[list[tuple[str, Path]], bool]:
    """Take a Preview of the following changes

    Args:
        input_path (str): The user given path

    Returns:
        list[tuple[str, Path]]: A preview of the whole operation
    """
    path: Path = Path(input_path).expanduser().resolve()

    if not path.is_dir():
        return [], False
    pairs = find_files(path)
    # Return the list
    return [(item.name, dest) for item, dest in pairs], True
