from __future__ import annotations

from enum import Enum


class RoleType(str, Enum):
    SYSTEM = 'system'
    HUMAN = 'human'
    CHAT_HISTORY = 'chat_history'
