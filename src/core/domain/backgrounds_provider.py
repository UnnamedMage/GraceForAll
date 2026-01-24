from abc import ABC, abstractmethod


class BackgroundsProvider(ABC):
    @abstractmethod
    def is_all_avalible(self) -> bool:
        pass

    @abstractmethod
    def import_missing(self) -> None:
        pass
