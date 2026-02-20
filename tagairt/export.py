"""Export utilities for generating .bib files and plain text reference lists."""

from tagairt.models import Reference, FormatStyle
from tagairt.formatters import get_formatter


def export_bib(refs: list[Reference]) -> str:
    """Generate a complete .bib file content from a list of references."""
    formatter = get_formatter(FormatStyle.BIBTEX)
    entries = formatter.format_batch(refs)
    return "\n\n".join(entries) + "\n"


def export_reference_list(refs: list[Reference], style: FormatStyle) -> str:
    """Generate a formatted reference list as plain text."""
    formatter = get_formatter(style, output_mode="plain")
    entries = formatter.format_batch(refs)
    return "\n\n".join(entries) + "\n"
