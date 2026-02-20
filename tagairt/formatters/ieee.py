"""IEEE reference formatter.

Implements IEEE referencing style with numerical citations.
Author initials come BEFORE surname (opposite of Harvard).
Sources numbered in order of appearance.
"""

from tagairt.formatters.base import BaseFormatter
from tagairt.formatters.helpers import (
    format_authors_ieee,
    format_editors_ieee,
    format_edition,
    abbreviate_month,
    italicize,
    add_trailing_punctuation,
    format_doi_ieee,
)
from tagairt.models import Reference, SourceType


class IEEEFormatter(BaseFormatter):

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
        """IEEE in-text citations are just [n] - number assigned externally."""
        return "[n]"

    def format_batch(self, refs: list[Reference]) -> list[str]:
        """IEEE: numbered in order of appearance (insertion order)."""
        return [f"[{i+1}] {self.format_reference(r)}" for i, r in enumerate(refs)]

    def _it(self, text: str) -> str:
        return italicize(text, self.mode)

    def _format_edition_ieee(self, edition: str) -> str:
        """IEEE edition format: '3rd ed.' not 'edn.'"""
        if not edition:
            return ""
        edition = edition.strip().rstrip(".")
        try:
            n = int(edition)
            if n == 1:
                return ""
            suffix = {1: "st", 2: "nd", 3: "rd"}.get(
                n % 10 if n % 100 not in (11, 12, 13) else 0, "th"
            )
            return f"{n}{suffix} ed."
        except ValueError:
            if edition.lower().endswith("ed"):
                return f"{edition}."
            return f"{edition} ed."

    def _format_book(self, ref: Reference) -> str:
        """Book: I. Surname, Title, Edition. Place: Publisher, Year."""
        authors = format_authors_ieee(ref.authors)
        parts = [f"{authors},"]
        parts.append(f"{self._it(ref.title)},")
        edn = self._format_edition_ieee(ref.edition)
        if edn:
            parts.append(edn)
        parts.append(f"{ref.place_of_publication}: {ref.publisher}, {ref.year}.")
        return " ".join(parts)

    def _format_edited_book(self, ref: Reference) -> str:
        """Edited book - handles both whole book and chapter references."""
        if ref.chapter_title and ref.authors:
            return self._format_chapter(ref)

        editors = format_editors_ieee(ref.editors)
        parts = [f"{editors},"]
        parts.append(f"{self._it(ref.title)},")
        edn = self._format_edition_ieee(ref.edition)
        if edn:
            parts.append(edn)
        parts.append(f"{ref.place_of_publication}: {ref.publisher}, {ref.year}.")
        return " ".join(parts)

    def _format_chapter(self, ref: Reference) -> str:
        """Chapter: I. Surname, "Chapter title," in Title, Edition, I. Editor, Ed. Place: Publisher, Year, pp. X-Y."""
        authors = format_authors_ieee(ref.authors)
        editors = format_editors_ieee(ref.editors)
        parts = [f'{authors}, "{ref.chapter_title},"']
        parts.append(f"in {self._it(ref.title)},")
        edn = self._format_edition_ieee(ref.edition)
        if edn:
            parts.append(edn)
        parts.append(f"{editors}")
        parts.append(f"{ref.place_of_publication}: {ref.publisher}, {ref.year},")
        parts.append(f"pp. {ref.page_range}.")
        return " ".join(parts)

    def _format_ebook(self, ref: Reference) -> str:
        """eBook: I. Surname, Title, Edition. Place: Publisher, Year. [Online]. Available: URL"""
        authors = format_authors_ieee(ref.authors)
        parts = [f"{authors},"]
        parts.append(f"{self._it(ref.title)},")
        edn = self._format_edition_ieee(ref.edition)
        if edn:
            parts.append(edn)
        if ref.place_of_publication and ref.publisher:
            parts.append(f"{ref.place_of_publication}: {ref.publisher}, {ref.year}.")
        else:
            parts.append(f"{ref.year}.")
        parts.append(f"[Online]. Available: {ref.url}")
        return " ".join(parts)

    def _format_journal(self, ref: Reference) -> str:
        """Journal: I. Surname, "Title," Abbreviated Journal, vol. X, no. Y, pp. Z, Month Year, doi:..."""
        authors = format_authors_ieee(ref.authors)
        parts = [f'{authors}, "{ref.title},"']

        journal_part = self._it(ref.journal_name)
        if ref.volume:
            journal_part += f", vol. {ref.volume}"
        if ref.issue:
            journal_part += f", no. {ref.issue}"
        if ref.page_range:
            journal_part += f", pp. {ref.page_range}"
        if ref.month:
            journal_part += f", {abbreviate_month(ref.month)}"
        journal_part += f" {ref.year}"
        journal_part += ","
        parts.append(journal_part)

        if ref.doi:
            parts.append(format_doi_ieee(ref.doi))
        else:
            parts[-1] = parts[-1].rstrip(",") + "."
        return " ".join(parts)

    def _format_conference(self, ref: Reference) -> str:
        """Conference: I. Surname, "Title," in Conf. Name, Location, Year, pp. X-Y."""
        authors = format_authors_ieee(ref.authors)
        parts = [f'{authors}, "{ref.title},"']
        parts.append(f"in {self._it(ref.conference_name)},")
        if ref.conference_location:
            parts.append(f"{ref.conference_location},")
        parts.append(f"{ref.year},")
        if ref.page_range:
            parts.append(f"pp. {ref.page_range}.")
        else:
            parts[-1] = parts[-1].rstrip(",") + "."
        if ref.doi:
            parts.append(format_doi_ieee(ref.doi))
        return " ".join(parts)

    def _format_webpage(self, ref: Reference) -> str:
        """Webpage: I. Surname, "Title." Website. Accessed: date. [Online]. Available: URL"""
        title_with_punct = add_trailing_punctuation(ref.title)
        if ref.authors:
            authors = format_authors_ieee(ref.authors)
            parts = [f'{authors}, "{title_with_punct}"']
        else:
            parts = [f'"{title_with_punct}"']

        if ref.publication_name:
            parts.append(f"{ref.publication_name}.")

        if ref.accessed_date:
            parts.append(f"Accessed: {ref.accessed_date}.")
        parts.append(f"[Online]. Available: {ref.url}")
        return " ".join(parts)

    def _format_document_from_webpage(self, ref: Reference) -> str:
        """Document from webpage: I. Surname, "Title," Year. Accessed: date. [Online]. Available: URL"""
        if ref.authors:
            authors = format_authors_ieee(ref.authors)
            parts = [f'{authors}, "{ref.title},"']
        else:
            parts = [f'"{ref.title},"']

        parts.append(f"{ref.year}.")
        if ref.accessed_date:
            parts.append(f"Accessed: {ref.accessed_date}.")
        parts.append(f"[Online]. Available: {ref.url}")
        return " ".join(parts)

    def _format_online_news(self, ref: Reference) -> str:
        """Online news: I. Surname, "Title," Publication, day month, Year. [Online]. Available: URL"""
        authors = format_authors_ieee(ref.authors)
        parts = [f'{authors}, "{ref.title},"']
        pub = self._it(ref.publication_name)
        if ref.day_month:
            pub += f", {ref.day_month}"
        pub += f", {ref.year}."
        parts.append(pub)
        parts.append(f"[Online]. Available: {ref.url}")
        return " ".join(parts)

    def _format_blog(self, ref: Reference) -> str:
        """Blog: I. Surname, "Title," Blog Name, day month, Year. [Online]. Available: URL"""
        authors = format_authors_ieee(ref.authors)
        parts = [f'{authors}, "{ref.title},"']
        if ref.publication_name:
            pub = self._it(ref.publication_name)
            if ref.day_month:
                pub += f", {ref.day_month}"
            pub += f", {ref.year}."
            parts.append(pub)
        else:
            parts.append(f"{ref.year}.")
        parts.append(f"[Online]. Available: {ref.url}")
        return " ".join(parts)

    def _format_dataset(self, ref: Reference) -> str:
        """Dataset: I. Surname, "Title," Year. Distributed by Distributor. [Online]. Available: URL"""
        authors = format_authors_ieee(ref.authors)
        parts = [f'{authors}, "{ref.title},"']
        parts.append(f"{ref.year}.")
        if ref.dataset_version:
            parts.append(f"Version {ref.dataset_version}.")
        if ref.distributor:
            parts.append(f"Distributed by {ref.distributor}.")
        parts.append(f"[Online]. Available: {ref.url}")
        return " ".join(parts)

    def _format_thesis(self, ref: Reference) -> str:
        """Thesis: I. Surname, "Title," Type, Institution, Year."""
        authors = format_authors_ieee(ref.authors)
        parts = [f'{authors}, "{ref.title},"']
        parts.append(f"{ref.thesis_type}, {ref.institution}, {ref.year}.")
        return " ".join(parts)

    def _format_social_media(self, ref: Reference) -> str:
        """Social media: I. Surname, "Title/Post." Platform. post_date. [Online]. Available: URL"""
        authors = format_authors_ieee(ref.authors)
        parts = [f'{authors}, "{ref.title}."']
        parts.append(f"{ref.platform}.")
        if ref.post_date:
            parts.append(f"{ref.post_date}.")
        parts.append(f"[Online]. Available: {ref.url}")
        return " ".join(parts)

    def _format_online_video(self, ref: Reference) -> str:
        """Online video: Author/Channel, "Title." [Online Video]. Available: URL"""
        if ref.authors:
            name = format_authors_ieee(ref.authors)
        elif ref.channel:
            name = ref.channel
        else:
            name = ""

        parts = []
        if name:
            parts.append(f'{name}, "{ref.title}."')
        else:
            parts.append(f'"{ref.title}."')
        parts.append("[Online Video].")
        parts.append(f"Available: {ref.url}")
        return " ".join(parts)
