"""Formatter factory."""

from tagairt.models import FormatStyle
from tagairt.formatters.base import BaseFormatter
from tagairt.formatters.harvard import HarvardFormatter
from tagairt.formatters.ieee import IEEEFormatter
from tagairt.formatters.bibtex import BibTeXFormatter


def get_formatter(style: FormatStyle, output_mode: str = "html") -> BaseFormatter:
    """Return the appropriate formatter for the given style."""
    mapping = {
        FormatStyle.HARVARD: HarvardFormatter,
        FormatStyle.IEEE: IEEEFormatter,
        FormatStyle.BIBTEX: BibTeXFormatter,
    }
    formatter_cls = mapping.get(style)
    if not formatter_cls:
        raise ValueError(f"Unknown format style: {style}")
    if formatter_cls == BibTeXFormatter:
        return formatter_cls()
    return formatter_cls(output_mode=output_mode)
