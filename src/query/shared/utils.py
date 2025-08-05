from __future__ import annotations

import sys
from functools import lru_cache
from pathlib import Path

from shared.settings import Settings
sys.path.append(str(Path(__file__).parent.parent))
print('Project root:', str(Path(__file__).parent.parent))

sys.path.append(str(Path(__file__).parent.parent))


@lru_cache
def get_settings():
    return Settings()
