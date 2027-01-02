from enum import StrEnum

class GetPlayerModerationActionType0(StrEnum):
    BAN = "ban"
    DISPUTE = "dispute"
    KICK = "kick"
    RESTORE = "restore"
    UNBAN = "unban"
    VOID = "void"
    WARN = "warn"

    def __str__(self) -> str:
        return str(self.value)
