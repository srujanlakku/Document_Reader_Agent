import os
from typing import Iterable


def ensure_data_dirs(paths: Iterable[str]):
    for path in paths:
        os.makedirs(path, exist_ok=True)
