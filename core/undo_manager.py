
import json
import shutil
from pathlib import Path
from datetime import datetime


PROJECT_FOLDER = Path(__file__).resolve().parent.parent

DATA_FOLDER = PROJECT_FOLDER / "data"

HISTORY_FILE = DATA_FOLDER / "history.json"

DATA_FOLDER.mkdir(exist_ok=True)


def load_history():

    if not HISTORY_FILE.exists():
        return []

    try:

        with open(
            HISTORY_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            return json.load(file)

    except (json.JSONDecodeError, OSError):
        return []


def save_history(history):

    temporary_file = HISTORY_FILE.with_suffix(".tmp")

    with open(
        temporary_file,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            history,
            file,
            indent=4
        )

    temporary_file.replace(HISTORY_FILE)


def record_operation(old_path, new_path, operation):

    history = load_history()

    history.append({
        "old_path": str(old_path),
        "new_path": str(new_path),
        "operation": operation,
        "time": datetime.now().isoformat(),
        "undone": False
    })

    save_history(history)


def undo_last_operation():

    history = load_history()

    for entry in reversed(history):

        if entry["undone"]:
            continue

        old_path = Path(entry["old_path"])
        new_path = Path(entry["new_path"])

        if not new_path.exists():
            raise FileNotFoundError(
                f"Cannot find: {new_path}"
            )

        if old_path.exists():
            raise FileExistsError(
                f"Cannot restore because this path "
                f"already exists: {old_path}"
            )

        old_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        shutil.move(
            str(new_path),
            str(old_path)
        )

        entry["undone"] = True

        save_history(history)

        return entry

    return None
