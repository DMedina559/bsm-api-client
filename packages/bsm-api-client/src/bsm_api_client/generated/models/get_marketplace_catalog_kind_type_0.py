from enum import StrEnum

class GetMarketplaceCatalogKindType0(StrEnum):
    PLUGIN = "plugin"
    THEME = "theme"

    def __str__(self) -> str:
        return str(self.value)
