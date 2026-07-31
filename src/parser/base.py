from abc import ABC, abstractmethod

from schemas.document import DocumentPage


class BaseParser(ABC):
    @abstractmethod
    def parse(self) -> list[DocumentPage]:
        pass
