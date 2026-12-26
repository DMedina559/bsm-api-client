from enum import StrEnum

class GetPluginMarketplaceKindType0(StrEnum):
    PLUGIN = "plugin"
    THEME = "theme"

    def __str__(self) -> str:
        return str(self.value)
