from enum import StrEnum

class ListPlayersStatusType0(StrEnum):
    OFFLINE = "offline"
    ONLINE = "online"
    PENDING = "pending"

    def __str__(self) -> str:
        return str(self.value)
