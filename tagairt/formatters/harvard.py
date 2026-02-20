"""Harvard (NCI) reference formatter.

Implements the National College of Ireland Harvard referencing style.
Author-date system with alphabetical reference list.

Formats verified against NCI Library Harvard Quick Guide and Full Guide.
Key Harvard conventions:
  - Accessed dates use square brackets: [Accessed 30 June 2023].
  - DOIs are written as full URLs: https://doi.org/...
  - No [Online] tag (that is IEEE style)
"""

from tagairt.formatters.base import BaseFormatter
from tagairt.formatters.helpers import (
    format_authors_harvard,
    format_editors_harvard,
    format_inline_harvard,
    format_edition,
    format_doi_as_url,
    italicize,
)
from tagairt.models import Reference, SourceType


class HarvardFormatter(BaseFormatter):

    def __init__(self, output_mode: str = "html"):
        self.mode = output_mode
        self._dispatch = {
            SourceType.BOOK: self._format_book,
            SourceType.EDITED_BOOK: self._format_edited_book,
            SourceType.CHAPTER_IN_EDITED_BOOK: self._format_chapter,
            SourceType.EBOOK: self._format_ebook,
            SourceType.JOURNAL_ARTICLE: self._format_journal,
            SourceType.CONFERENCE_PAPER: self._format_conference,
            SourceType.WEBPAGE: self._format_webpage,
            SourceType.DOCUMENT_FROM_WEBPAGE: self._format_document_from_webpage,
            SourceType.ONLINE_NEWS: self._format_online_news,
            SourceType.BLOG: self._format_blog,
            SourceType.DATASET: self._format_dataset,
            SourceType.THESIS: self._format_thesis,
            SourceType.SOCIAL_MEDIA: self._format_social_media,
            SourceType.ONLINE_VIDEO: self._format_online_video,
        }

    def format_reference(self, ref: Reference) -> str:
        handler = self._dispatch.get(ref.source_type)
        if not handler:
            raise ValueError(f"Unsupported source type: {ref.source_type}")
        return handler(ref)

    def format_inline_citation(self, ref: Reference) -> str:
        return format_inline_harvard(ref.authors, ref.year or "n.d.")

    def format_batch(self, refs: list[Reference]) -> list[str]:
        """Harvard: alphabetical by first author surname."""
        sorted_refs = sorted(
            refs,
            key=lambda r: (r.authors[0].surname.lower() if r.authors else r.title or "").lower()
        )
        return [self.format_reference(r) for r in sorted_refs]

    def _it(self, text: str) -> str:
        """Italicize helper."""
        return italicize(text, self.mode)

    def _format_book(self, ref: Reference) -> str:
        """Book: Surname, I. (Year) Title. Edition. Place: Publisher."""
        authors = format_authors_harvard(ref.authors)
        parts = [f"{authors} ({ref.year})"]
        parts.append(f"{self._it(ref.title)}.")
        edn = format_edition(ref.edition)
        if edn:
            parts.append(edn)
        parts.append(f"{ref.place_of_publication}: {ref.publisher}.")
        return " ".join(parts)

    def _format_edited_book(self, ref: Reference) -> str:
        """Edited book - handles both whole book and chapter references.

        If chapter_title and authors are provided, formats as chapter:
          Author (Year) 'Chapter title', in Editor (ed.) Book Title. Place: Publisher, pp. X-Y.
        Otherwise formats as whole edited book:
          Editor (ed.) (Year) Title. Edition. Place: Publisher.
        """
        if ref.chapter_title and ref.authors:
            # Format as chapter in edited book
            return self._format_chapter(ref)

        # Format as whole edited book
        editors = format_editors_harvard(ref.editors)
        parts = [f"{editors} ({ref.year})"]
        parts.append(f"{self._it(ref.title)}.")
        edn = format_edition(ref.edition)
        if edn:
            parts.append(edn)
        parts.append(f"{ref.place_of_publication}: {ref.publisher}.")
        return " ".join(parts)

    def _format_chapter(self, ref: Reference) -> str:
        """Chapter: Author (Year) 'Chapter title', in Editor (ed.) Book Title. Place: Publisher, pp. X-Y."""
        authors = format_authors_harvard(ref.authors)
        editors = format_editors_harvard(ref.editors)
        parts = [f"{authors} ({ref.year})"]
        parts.append(f"'{ref.chapter_title}',")
        parts.append(f"in {editors}")
        parts.append(f"{self._it(ref.title)}.")
        edn = format_edition(ref.edition)
        if edn:
            parts.append(edn)
        parts.append(f"{ref.place_of_publication}: {ref.publisher},")
        parts.append(f"pp. {ref.page_range}.")
        return " ".join(parts)

    def _format_ebook(self, ref: Reference) -> str:
        """eBook: Author (Year) Title. Edition. Available at: URL [Accessed date]."""
        authors = format_authors_harvard(ref.authors)
        parts = [f"{authors} ({ref.year})"]
        parts.append(f"{self._it(ref.title)}.")
        edn = format_edition(ref.edition)
        if edn:
            parts.append(edn)
        if ref.place_of_publication and ref.publisher:
            parts.append(f"{ref.place_of_publication}: {ref.publisher}.")
        parts.append(f"Available at: {ref.url}")
        parts.append(f"[Accessed {ref.accessed_date}].")
        return " ".join(parts)

    def _format_journal(self, ref: Reference) -> str:
        """Journal: Author (Year) 'Title', Journal, Vol(Issue), pp. X-Y. https://doi.org/..."""
        authors = format_authors_harvard(ref.authors)
        parts = [f"{authors} ({ref.year})"]
        parts.append(f"'{ref.title}',")

        journal_str = self._it(ref.journal_name)
        if ref.volume and ref.issue:
            journal_str += f", {ref.volume}({ref.issue})"
        elif ref.volume:
            journal_str += f", {ref.volume}"

        if ref.page_range:
            journal_str += f", pp. {ref.page_range}"
        journal_str += "."
        parts.append(journal_str)

        if ref.doi:
            parts.append(format_doi_as_url(ref.doi))
        elif ref.url:
            parts.append(f"Available at: {ref.url}")
            if ref.accessed_date:
                parts.append(f"[Accessed {ref.accessed_date}].")
        return " ".join(parts)

    def _format_conference(self, ref: Reference) -> str:
        """Conference: Author (Year) 'Paper title', in Conference. Location, date, pp. X-Y. https://doi.org/..."""
        authors = format_authors_harvard(ref.authors)
        parts = [f"{authors} ({ref.year})"]
        parts.append(f"'{ref.title}',")
        parts.append(f"in {self._it(ref.conference_name)}.")
        if ref.conference_location:
            parts.append(f"{ref.conference_location},")
        if ref.conference_date:
            parts.append(f"{ref.conference_date},")
        if ref.page_range:
            parts.append(f"pp. {ref.page_range}.")
        else:
            # Remove trailing comma and add period
            parts[-1] = parts[-1].rstrip(",") + "."
        if ref.doi:
            parts.append(format_doi_as_url(ref.doi) + ".")
        return " ".join(parts)

    def _format_webpage(self, ref: Reference) -> str:
        """Webpage: Author (Year) Title. Available at: URL [Accessed date]."""
        if ref.authors:
            name = format_authors_harvard(ref.authors)
        else:
            name = ""

        parts = []
        if name:
            parts.append(f"{name} ({ref.year})")
        else:
            parts.append(f"({ref.year})")
        parts.append(f"{self._it(ref.title)}.")
        parts.append(f"Available at: {ref.url}")
        parts.append(f"[Accessed {ref.accessed_date}].")
        return " ".join(parts)

    def _format_document_from_webpage(self, ref: Reference) -> str:
        """Document from webpage: Author (Year) Title. Available at: URL [Accessed date]."""
        if ref.authors:
            name = format_authors_harvard(ref.authors)
        else:
            name = ""

        parts = []
        if name:
            parts.append(f"{name} ({ref.year})")
        else:
            parts.append(f"({ref.year})")
        parts.append(f"{self._it(ref.title)}.")
        parts.append(f"Available at: {ref.url}")
        parts.append(f"[Accessed {ref.accessed_date}].")
        return " ".join(parts)

    def _format_online_news(self, ref: Reference) -> str:
        """Online news: Author (Year) 'Title', Publication, day month. Available at: URL [Accessed date]."""
        authors = format_authors_harvard(ref.authors)
        parts = [f"{authors} ({ref.year})"]
        parts.append(f"'{ref.title}',")
        pub = self._it(ref.publication_name)
        if ref.day_month:
            pub += f", {ref.day_month}"
        pub += "."
        parts.append(pub)
        parts.append(f"Available at: {ref.url}")
        parts.append(f"[Accessed {ref.accessed_date}].")
        return " ".join(parts)

    def _format_blog(self, ref: Reference) -> str:
        """Blog: Author (Year) 'Title', Blog Name, day month. Available at: URL [Accessed date]."""
        authors = format_authors_harvard(ref.authors)
        parts = [f"{authors} ({ref.year})"]
        parts.append(f"'{ref.title}',")
        if ref.publication_name:
            pub = self._it(ref.publication_name)
            if ref.day_month:
                pub += f", {ref.day_month}"
            pub += "."
            parts.append(pub)
        parts.append(f"Available at: {ref.url}")
        parts.append(f"[Accessed {ref.accessed_date}].")
        return " ".join(parts)

    def _format_dataset(self, ref: Reference) -> str:
        """Dataset: Author (Year) Title. Version. Distributor. Available at: URL."""
        authors = format_authors_harvard(ref.authors)
        parts = [f"{authors} ({ref.year})"]
        parts.append(f"{self._it(ref.title)}.")
        if ref.dataset_version:
            parts.append(f"Version {ref.dataset_version}.")
        if ref.distributor:
            parts.append(f"{ref.distributor}.")
        parts.append(f"Available at: {ref.url}.")
        return " ".join(parts)

    def _format_thesis(self, ref: Reference) -> str:
        """Thesis: Author (Year) Title. Type. Institution."""
        authors = format_authors_harvard(ref.authors)
        parts = [f"{authors} ({ref.year})"]
        parts.append(f"{self._it(ref.title)}.")
        parts.append(f"{ref.thesis_type}.")
        parts.append(f"{ref.institution}.")
        return " ".join(parts)

    def _format_social_media(self, ref: Reference) -> str:
        """Social media: Author (Year) Title. [Platform]. post_date. Available at: URL [Accessed date]."""
        authors = format_authors_harvard(ref.authors)
        parts = [f"{authors} ({ref.year})"]
        parts.append(f"{ref.title}.")
        parts.append(f"[{ref.platform}].")
        if ref.post_date:
            parts.append(f"{ref.post_date}.")
        parts.append(f"Available at: {ref.url}")
        parts.append(f"[Accessed {ref.accessed_date}].")
        return " ".join(parts)

    def _format_online_video(self, ref: Reference) -> str:
        """Online video: Author/Channel (Year) Title. [Online video]. Available at: URL [Accessed date]."""
        if ref.authors:
            name = format_authors_harvard(ref.authors)
        elif ref.channel:
            name = ref.channel
        else:
            name = ""

        parts = []
        if name:
            parts.append(f"{name} ({ref.year})")
        else:
            parts.append(f"({ref.year})")
        parts.append(f"{self._it(ref.title)}.")
        parts.append("[Online video].")
        parts.append(f"Available at: {ref.url}")
        parts.append(f"[Accessed {ref.accessed_date}].")
        return " ".join(parts)
