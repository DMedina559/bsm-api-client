from enum import StrEnum

class GetPlayerLeaderboardMetric(StrEnum):
    PLAYTIME = "playtime"
    SESSIONS = "sessions"

    def __str__(self) -> str:
        return str(self.value)
