from enum import StrEnum

class RotateHostCredentialResponseKind(StrEnum):
    BACKUP = "backup"
    JWT = "jwt"
    MFA = "mfa"

    def __str__(self) -> str:
        return str(self.value)
