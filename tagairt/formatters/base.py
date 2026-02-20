"""Abstract base formatter class."""

from abc import ABC, abstractmethod
from tagairt.models import Reference


class BaseFormatter(ABC):
    """All formatters implement this interface."""

    @abstractmethod
    def format_reference(self, ref: Reference) -> str:
        """Return the fully formatted reference string."""
        ...

    @abstractmethod
    def format_inline_citation(self, ref: Reference) -> str:
        """Return the in-text citation string."""
        ...

    def format_batch(self, refs: list[Reference]) -> list[str]:
        """Format multiple references. Subclasses may override for ordering."""
        return [self.format_reference(r) for r in refs]
