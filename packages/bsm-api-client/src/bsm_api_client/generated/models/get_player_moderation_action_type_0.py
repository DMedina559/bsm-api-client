from enum import StrEnum

class GetPlayerModerationActionType0(StrEnum):
    BAN = "ban"
    KICK = "kick"
    UNBAN = "unban"
    WARN = "warn"

    def __str__(self) -> str:
        return str(self.value)
