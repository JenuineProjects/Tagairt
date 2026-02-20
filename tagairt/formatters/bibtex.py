"""BibTeX reference formatter.

Generates BibTeX entries (.bib format) for use with LaTeX.
"""

import re
from tagairt.formatters.base import BaseFormatter
from tagairt.formatters.helpers import format_authors_bibtex
from tagairt.models import Reference, SourceType


BIBTEX_ENTRY_MAP = {
    SourceType.BOOK: "@book",
    SourceType.EDITED_BOOK: "@book",
    SourceType.CHAPTER_IN_EDITED_BOOK: "@incollection",
    SourceType.EBOOK: "@book",
    SourceType.JOURNAL_ARTICLE: "@article",
    SourceType.CONFERENCE_PAPER: "@inproceedings",
    SourceType.WEBPAGE: "@misc",
    SourceType.DOCUMENT_FROM_WEBPAGE: "@misc",
    SourceType.ONLINE_NEWS: "@misc",
    SourceType.BLOG: "@misc",
    SourceType.DATASET: "@misc",
    SourceType.THESIS: "@phdthesis",
    SourceType.SOCIAL_MEDIA: "@misc",
    SourceType.ONLINE_VIDEO: "@misc",
}


class BibTeXFormatter(BaseFormatter):

    def format_reference(self, ref: Reference) -> str:
        entry_type = BIBTEX_ENTRY_MAP.get(ref.source_type, "@misc")
        # Override for master's thesis
        if ref.source_type == SourceType.THESIS and ref.thesis_type:
            if "master" in ref.thesis_type.lower():
                entry_type = "@mastersthesis"

        key = self._generate_key(ref)
        fields = self._build_fields(ref)

        lines = [f"{entry_type}{{{key},"]
        for name, value in fields:
            lines.append(f"  {name} = {{{value}}},")
        lines.append("}")
        return "\n".join(lines)

    def format_inline_citation(self, ref: Reference) -> str:
        """BibTeX in-text citation: \\cite{key}"""
        key = self._generate_key(ref)
        return f"\\cite{{{key}}}"

    def format_batch(self, refs: list[Reference]) -> list[str]:
        return [self.format_reference(r) for r in refs]

    def _generate_key(self, ref: Reference) -> str:
        """Generate a citation key: surname + year + first title word."""
        if ref.authors:
            surname = ref.authors[0].surname.lower()
        else:
            surname = "anon"
        # Clean surname for key
        surname = re.sub(r"[^a-z]", "", surname)
        year = ref.year or "nodate"
        if ref.title:
            # Get first significant word (skip articles)
            words = ref.title.split()
            skip = {"a", "an", "the", "of", "in", "on", "for", "and", "to"}
            word = ""
            for w in words:
                if w.lower() not in skip:
                    word = re.sub(r"[^a-zA-Z]", "", w).lower()
                    break
            if not word and words:
                word = re.sub(r"[^a-zA-Z]", "", words[0]).lower()
        else:
            word = "untitled"
        return f"{surname}{year}{word}"

    def _build_fields(self, ref: Reference) -> list[tuple[str, str]]:
        """Build list of (field_name, value) tuples for the BibTeX entry."""
        fields = []

        # Author / Editor
        if ref.authors:
            fields.append(("author", format_authors_bibtex(ref.authors)))
        if ref.editors:
            fields.append(("editor", format_authors_bibtex(ref.editors)))

        # Title
        if ref.source_type == SourceType.CHAPTER_IN_EDITED_BOOK:
            if ref.chapter_title:
                fields.append(("title", ref.chapter_title))
            if ref.title:
                fields.append(("booktitle", ref.title))
        else:
            if ref.title:
                fields.append(("title", ref.title))

        # Year
        if ref.year:
            fields.append(("year", ref.year))

        # Publisher / Place
        if ref.publisher:
            fields.append(("publisher", ref.publisher))
        if ref.place_of_publication:
            fields.append(("address", ref.place_of_publication))

        # Edition
        if ref.edition:
            fields.append(("edition", ref.edition))

        # Journal fields
        if ref.journal_name:
            fields.append(("journal", ref.journal_name))
        if ref.volume:
            fields.append(("volume", ref.volume))
        if ref.issue:
            fields.append(("number", ref.issue))

        # Pages
        if ref.page_range:
            fields.append(("pages", ref.page_range))

        # DOI
        if ref.doi:
            fields.append(("doi", ref.doi))

        # URL
        if ref.url:
            fields.append(("url", ref.url))

        # Month
        if ref.month:
            fields.append(("month", ref.month.lower()[:3]))

        # Conference
        if ref.conference_name:
            fields.append(("booktitle", ref.conference_name))
        if ref.conference_location:
            fields.append(("address", ref.conference_location))

        # Thesis
        if ref.institution:
            fields.append(("school", ref.institution))
        if ref.thesis_type:
            fields.append(("type", ref.thesis_type))

        # Access note
        if ref.accessed_date:
            fields.append(("note", f"Accessed: {ref.accessed_date}"))

        # Platform for social media / video
        if ref.platform:
            fields.append(("howpublished", ref.platform))
        elif ref.channel:
            fields.append(("howpublished", f"YouTube: {ref.channel}"))

        return fields
