from enum import StrEnum

class GeneratePluginCredentialsResponseReadiness(StrEnum):
    CONFIGURED = "configured"
    CORRUPT = "corrupt"
    INCOMPLETE = "incomplete"
    INVALID = "invalid"
    UNCONFIGURED = "unconfigured"

    def __str__(self) -> str:
        return str(self.value)
