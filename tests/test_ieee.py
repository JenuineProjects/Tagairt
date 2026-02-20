"""Tests for IEEE formatter using examples from the NCI IEEE guide."""

import pytest
from tagairt.models import Reference, Author, SourceType
from tagairt.formatters.ieee import IEEEFormatter


@pytest.fixture
def formatter():
    return IEEEFormatter(output_mode="html")


class TestIEEEBooks:
    def test_book_one_author(self, formatter):
        ref = Reference(
            source_type=SourceType.BOOK,
            authors=[Author(surname="Zobel", initials="J.")],
            year="2014",
            title="Writing for Computer Science",
            edition="3",
            place_of_publication="London",
            publisher="Springer",
        )
        result = formatter.format_reference(ref)
        assert "J. Zobel," in result
        assert "Writing for Computer Science" in result
        assert "3rd ed." in result
        assert "London: Springer, 2014." in result

    def test_book_two_authors(self, formatter):
        ref = Reference(
            source_type=SourceType.BOOK,
            authors=[
                Author(surname="Russell", initials="S."),
                Author(surname="Norvig", initials="P."),
            ],
            year="2021",
            title="Artificial Intelligence: A Modern Approach",
            edition="4",
            place_of_publication="Hoboken",
            publisher="Pearson",
        )
        result = formatter.format_reference(ref)
        assert "S. Russell and P. Norvig," in result
        assert "4th ed." in result


class TestIEEEJournals:
    def test_journal_with_doi(self, formatter):
        ref = Reference(
            source_type=SourceType.JOURNAL_ARTICLE,
            authors=[Author(surname="Smith", initials="A.B.")],
            year="2023",
            title="Deep learning for NLP",
            journal_name="IEEE Trans. Neural Netw.",
            volume="34",
            issue="5",
            page_range="1234-1245",
            month="May",
            doi="10.1109/TNN.2023.1234567",
        )
        result = formatter.format_reference(ref)
        assert 'A.B. Smith, "Deep learning for NLP,"' in result
        assert "vol. 34" in result
        assert "no. 5" in result
        assert "pp. 1234-1245" in result
        assert "May" in result
        assert "doi: 10.1109/TNN.2023.1234567." in result


class TestIEEEWebpages:
    def test_webpage(self, formatter):
        ref = Reference(
            source_type=SourceType.WEBPAGE,
            authors=[
                Author(surname="Holdsworth", initials="J."),
                Author(surname="Scapicchio", initials="M."),
            ],
            year="2024",
            title="What is deep learning?",
            publication_name="IBM.com",
            url="https://www.ibm.com/topics/deep-learning",
            accessed_date="June 19, 2024",
        )
        result = formatter.format_reference(ref)
        assert '"What is deep learning?"' in result
        assert "IBM.com." in result
        assert "Accessed: June 19, 2024." in result
        assert "[Online]. Available:" in result


class TestIEEEBatch:
    def test_numerical_ordering(self, formatter):
        refs = [
            Reference(
                source_type=SourceType.BOOK,
                authors=[Author(surname="First", initials="A.")],
                year="2020", title="First Book",
                place_of_publication="London", publisher="Press",
            ),
            Reference(
                source_type=SourceType.BOOK,
                authors=[Author(surname="Second", initials="B.")],
                year="2021", title="Second Book",
                place_of_publication="London", publisher="Press",
            ),
        ]
        results = formatter.format_batch(refs)
        assert results[0].startswith("[1]")
        assert results[1].startswith("[2]")


class TestIEEEMonthAbbreviations:
    def test_abbreviated_months(self, formatter):
        ref = Reference(
            source_type=SourceType.JOURNAL_ARTICLE,
            authors=[Author(surname="Test", initials="A.")],
            year="2023", title="Test", journal_name="J. Test",
            volume="1", month="September",
        )
        result = formatter.format_reference(ref)
        assert "Sept." in result

    def test_non_abbreviated_months(self, formatter):
        ref = Reference(
            source_type=SourceType.JOURNAL_ARTICLE,
            authors=[Author(surname="Test", initials="A.")],
            year="2023", title="Test", journal_name="J. Test",
            volume="1", month="May",
        )
        result = formatter.format_reference(ref)
        assert "May" in result
