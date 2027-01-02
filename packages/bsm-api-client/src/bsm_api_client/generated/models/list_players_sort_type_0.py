from enum import StrEnum

class ListPlayersSortType0(StrEnum):
    FIRST_SEEN = "first_seen"
    LAST_SEEN = "last_seen"
    NAME = "name"
    WARNINGS = "warnings"

    def __str__(self) -> str:
        return str(self.value)
