from enum import StrEnum

class UpdatePluginCredentialsResponseReadiness(StrEnum):
    CONFIGURED = "configured"
    CORRUPT = "corrupt"
    INCOMPLETE = "incomplete"
    INVALID = "invalid"
    UNCONFIGURED = "unconfigured"

    def __str__(self) -> str:
        return str(self.value)
