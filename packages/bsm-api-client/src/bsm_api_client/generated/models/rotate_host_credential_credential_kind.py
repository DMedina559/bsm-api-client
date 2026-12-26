from enum import StrEnum

class RotateHostCredentialCredentialKind(StrEnum):
    BACKUP = "backup"
    JWT = "jwt"
    MFA = "mfa"

    def __str__(self) -> str:
        return str(self.value)
