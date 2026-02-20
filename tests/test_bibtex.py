"""Tests for BibTeX formatter."""

import pytest
from tagairt.models import Reference, Author, SourceType
from tagairt.formatters.bibtex import BibTeXFormatter


@pytest.fixture
def formatter():
    return BibTeXFormatter()


class TestBibTeXEntryTypes:
    def test_book_entry(self, formatter):
        ref = Reference(
            source_type=SourceType.BOOK,
            authors=[Author(surname="Goodfellow", initials="I.")],
            year="2016",
            title="Deep Learning",
            publisher="MIT Press",
            place_of_publication="Cambridge",
        )
        result = formatter.format_reference(ref)
        assert result.startswith("@book{")
        assert "author = {Goodfellow, I.}," in result
        assert "title = {Deep Learning}," in result
        assert "year = {2016}," in result
        assert "publisher = {MIT Press}," in result

    def test_article_entry(self, formatter):
        ref = Reference(
            source_type=SourceType.JOURNAL_ARTICLE,
            authors=[Author(surname="LeCun", initials="Y.")],
            year="2015",
            title="Deep learning",
            journal_name="Nature",
            volume="521",
            page_range="436-444",
            doi="10.1038/nature14539",
        )
        result = formatter.format_reference(ref)
        assert result.startswith("@article{")
        assert "journal = {Nature}," in result
        assert "volume = {521}," in result
        assert "doi = {10.1038/nature14539}," in result

    def test_inproceedings_entry(self, formatter):
        ref = Reference(
            source_type=SourceType.CONFERENCE_PAPER,
            authors=[Author(surname="Vaswani", initials="A.")],
            year="2017",
            title="Attention Is All You Need",
            conference_name="NeurIPS",
        )
        result = formatter.format_reference(ref)
        assert result.startswith("@inproceedings{")
        assert "booktitle = {NeurIPS}," in result

    def test_webpage_misc_entry(self, formatter):
        ref = Reference(
            source_type=SourceType.WEBPAGE,
            authors=[Author(surname="OpenAI", is_corporate=True)],
            year="2023",
            title="GPT-4 Technical Report",
            url="https://openai.com/research/gpt-4",
            accessed_date="1 January 2024",
        )
        result = formatter.format_reference(ref)
        assert result.startswith("@misc{")
        assert "author = {{OpenAI}}," in result  # corporate in braces
        assert "url = {https://openai.com/research/gpt-4}," in result

    def test_masters_thesis(self, formatter):
        ref = Reference(
            source_type=SourceType.THESIS,
            authors=[Author(surname="Murphy", initials="K.")],
            year="2024",
            title="AI in Business",
            thesis_type="Master's thesis",
            institution="NCI",
        )
        result = formatter.format_reference(ref)
        assert result.startswith("@mastersthesis{")

    def test_phd_thesis(self, formatter):
        ref = Reference(
            source_type=SourceType.THESIS,
            authors=[Author(surname="Murphy", initials="K.")],
            year="2024",
            title="AI in Business",
            thesis_type="PhD thesis",
            institution="NCI",
        )
        result = formatter.format_reference(ref)
        assert result.startswith("@phdthesis{")


class TestBibTeXCitationKeys:
    def test_key_generation(self, formatter):
        ref = Reference(
            source_type=SourceType.BOOK,
            authors=[Author(surname="Smith", initials="J.")],
            year="2024",
            title="Machine Learning Basics",
            publisher="Press",
            place_of_publication="London",
        )
        result = formatter.format_reference(ref)
        assert "@book{smith2024machine," in result

    def test_key_skips_articles(self, formatter):
        ref = Reference(
            source_type=SourceType.BOOK,
            authors=[Author(surname="Jones", initials="A.")],
            year="2023",
            title="The Art of Programming",
            publisher="Press",
            place_of_publication="London",
        )
        result = formatter.format_reference(ref)
        assert "jones2023art" in result


class TestBibTeXInlineCitation:
    def test_cite_command(self, formatter):
        ref = Reference(
            source_type=SourceType.BOOK,
            authors=[Author(surname="Smith", initials="J.")],
            year="2024",
            title="Machine Learning Basics",
        )
        result = formatter.format_inline_citation(ref)
        assert result == "\\cite{smith2024machine}"


class TestBibTeXMultipleAuthors:
    def test_bibtex_author_format(self, formatter):
        ref = Reference(
            source_type=SourceType.BOOK,
            authors=[
                Author(surname="Smith", initials="J."),
                Author(surname="Jones", initials="A.B."),
            ],
            year="2024",
            title="Test Book",
            publisher="Press",
            place_of_publication="London",
        )
        result = formatter.format_reference(ref)
        assert "author = {Smith, J. and Jones, A.B.}," in result
