"""Input validation for reference fields."""

from tagairt.models import Reference, SourceType


REQUIRED_FIELDS: dict[SourceType, list[str]] = {
    SourceType.BOOK: ["authors", "year", "title", "publisher", "place_of_publication"],
    SourceType.CHAPTER_IN_EDITED_BOOK: [
        "authors", "year", "chapter_title", "editors", "title",
        "publisher", "place_of_publication", "page_range",
    ],
    SourceType.EBOOK: ["authors", "year", "title", "publisher", "url", "accessed_date"],
    SourceType.JOURNAL_ARTICLE: ["authors", "year", "title", "journal_name", "volume"],
    SourceType.CONFERENCE_PAPER: ["authors", "year", "title", "conference_name"],
    SourceType.WEBPAGE: ["year", "title", "url", "accessed_date"],
    SourceType.DOCUMENT_FROM_WEBPAGE: ["year", "title", "url", "accessed_date"],
    SourceType.ONLINE_NEWS: ["authors", "year", "title", "publication_name", "url", "accessed_date"],
    SourceType.BLOG: ["authors", "year", "title", "url", "accessed_date"],
    SourceType.DATASET: ["authors", "year", "title", "url"],
    SourceType.THESIS: ["authors", "year", "title", "thesis_type", "institution"],
    SourceType.SOCIAL_MEDIA: ["authors", "year", "title", "platform", "url", "accessed_date"],
    SourceType.ONLINE_VIDEO: ["authors", "year", "title", "url", "accessed_date"],
}

# Edited book has two modes:
# - Chapter reference: needs authors, chapter_title, editors, title, publisher, place, page_range
# - Whole book reference: needs editors, year, title, publisher, place
EDITED_BOOK_CHAPTER_FIELDS = [
    "authors", "year", "chapter_title", "editors", "title",
    "publisher", "place_of_publication", "page_range",
]
EDITED_BOOK_WHOLE_FIELDS = [
    "editors", "year", "title", "publisher", "place_of_publication",
]


def validate_reference(ref: Reference) -> list[str]:
    """Validate that all required fields are present. Returns list of error messages."""
    errors = []

    if ref.source_type == SourceType.EDITED_BOOK:
        # If chapter details are provided, validate as chapter reference
        if ref.chapter_title or ref.authors:
            required = EDITED_BOOK_CHAPTER_FIELDS
        else:
            required = EDITED_BOOK_WHOLE_FIELDS
    else:
        required = REQUIRED_FIELDS.get(ref.source_type, [])

    for field_name in required:
        value = getattr(ref, field_name, None)
        if value is None or (isinstance(value, list) and len(value) == 0):
            label = field_name.replace("_", " ").title()
            errors.append(f"{label} is required for {ref.source_type.value.replace('_', ' ')}")
    return errors
