"""Core data models for Tagairt reference formatter."""

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class SourceType(Enum):
    BOOK = "book"
    EDITED_BOOK = "edited_book"
    CHAPTER_IN_EDITED_BOOK = "chapter_in_edited_book"
    EBOOK = "ebook"
    JOURNAL_ARTICLE = "journal_article"
    CONFERENCE_PAPER = "conference_paper"
    WEBPAGE = "webpage"
    DOCUMENT_FROM_WEBPAGE = "document_from_webpage"
    ONLINE_NEWS = "online_news"
    BLOG = "blog"
    DATASET = "dataset"
    THESIS = "thesis"
    SOCIAL_MEDIA = "social_media"
    ONLINE_VIDEO = "online_video"


class FormatStyle(Enum):
    HARVARD = "harvard"
    IEEE = "ieee"
    BIBTEX = "bibtex"


@dataclass
class Author:
    """A single author. Corporate authors use surname only with is_corporate=True."""
    surname: str
    initials: str = ""
    is_corporate: bool = False


@dataclass
class Reference:
    """Universal reference container. Unused fields are left as None."""
    source_type: SourceType
    authors: list[Author] = field(default_factory=list)

    # Common fields
    year: Optional[str] = None
    title: Optional[str] = None

    # Book fields
    edition: Optional[str] = None
    publisher: Optional[str] = None
    place_of_publication: Optional[str] = None

    # Edited book / chapter fields
    editors: list[Author] = field(default_factory=list)
    chapter_title: Optional[str] = None
    page_range: Optional[str] = None

    # eBook / online fields
    url: Optional[str] = None
    accessed_date: Optional[str] = None

    # Journal fields
    journal_name: Optional[str] = None
    volume: Optional[str] = None
    issue: Optional[str] = None
    doi: Optional[str] = None

    # Conference paper fields
    conference_name: Optional[str] = None
    conference_location: Optional[str] = None
    conference_date: Optional[str] = None

    # Thesis fields
    thesis_type: Optional[str] = None
    institution: Optional[str] = None

    # Social media fields
    platform: Optional[str] = None
    post_date: Optional[str] = None

    # Online video fields
    channel: Optional[str] = None

    # Dataset fields
    dataset_version: Optional[str] = None
    distributor: Optional[str] = None

    # News/Blog fields
    publication_name: Optional[str] = None
    day_month: Optional[str] = None

    # IEEE-specific
    month: Optional[str] = None
