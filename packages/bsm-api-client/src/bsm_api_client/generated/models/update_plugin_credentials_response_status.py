from enum import StrEnum

class UpdatePluginCredentialsResponseStatus(StrEnum):
    PARTIAL = "partial"
    SKIPPED = "skipped"
    SUCCESS = "success"

    def __str__(self) -> str:
        return str(self.value)
