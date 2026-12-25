from enum import StrEnum

class DeletePluginCredentialsResponseStatus(StrEnum):
    PARTIAL = "partial"
    SKIPPED = "skipped"
    SUCCESS = "success"

    def __str__(self) -> str:
        return str(self.value)
