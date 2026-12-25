from enum import StrEnum

class GetLogFileEntriesScope(StrEnum):
    APP = "app"
    SERVER = "server"

    def __str__(self) -> str:
        return str(self.value)
