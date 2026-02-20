"""Tests for Harvard (NCI) formatter using examples from the NCI guide."""

import pytest
from tagairt.models import Reference, Author, SourceType
from tagairt.formatters.harvard import HarvardFormatter


@pytest.fixture
def formatter():
    return HarvardFormatter(output_mode="html")


@pytest.fixture
def plain_formatter():
    return HarvardFormatter(output_mode="plain")


class TestHarvardBooks:
    def test_book_one_author(self, formatter):
        ref = Reference(
            source_type=SourceType.BOOK,
            authors=[Author(surname="Taylor", initials="S.")],
            year="2019",
            title="Resourcing and talent management",
            edition="7",
            place_of_publication="London",
            publisher="Kogan Page",
        )
        result = formatter.format_reference(ref)
        assert "Taylor, S. (2019)" in result
        assert "Resourcing and talent management" in result
        assert "7th edn." in result
        assert "London: Kogan Page." in result

    def test_book_two_authors(self, formatter):
        ref = Reference(
            source_type=SourceType.BOOK,
            authors=[
                Author(surname="Cole", initials="G.A."),
                Author(surname="Kelly", initials="P."),
            ],
            year="2020",
            title="Management: Theory and practice",
            edition="9",
            place_of_publication="Andover",
            publisher="Cengage",
        )
        result = formatter.format_reference(ref)
        assert "Cole, G.A. and Kelly, P. (2020)" in result
        assert "9th edn." in result
        assert "Andover: Cengage." in result

    def test_book_three_authors(self, formatter):
        ref = Reference(
            source_type=SourceType.BOOK,
            authors=[
                Author(surname="Robbins", initials="S.P."),
                Author(surname="Judge", initials="T.A."),
                Author(surname="Campbell", initials="T.T."),
            ],
            year="2017",
            title="Organizational behaviour",
            edition="2",
            place_of_publication="London",
            publisher="Pearson",
        )
        result = formatter.format_reference(ref)
        assert "Robbins, S.P., Judge, T.A. and Campbell, T.T. (2017)" in result
        assert "2nd edn." in result

    def test_book_corporate_author(self, formatter):
        ref = Reference(
            source_type=SourceType.BOOK,
            authors=[Author(surname="CIPD", is_corporate=True)],
            year="2020",
            title="HR fundamentals",
            place_of_publication="London",
            publisher="Kogan Page",
        )
        result = formatter.format_reference(ref)
        assert "CIPD (2020)" in result

    def test_book_no_edition(self, formatter):
        """First editions should not show edition."""
        ref = Reference(
            source_type=SourceType.BOOK,
            authors=[Author(surname="Smith", initials="J.")],
            year="2023",
            title="Introduction to AI",
            place_of_publication="Dublin",
            publisher="Academic Press",
        )
        result = formatter.format_reference(ref)
        assert "edn." not in result


class TestHarvardJournals:
    def test_journal_article(self, formatter):
        ref = Reference(
            source_type=SourceType.JOURNAL_ARTICLE,
            authors=[Author(surname="Murphy", initials="C.")],
            year="2021",
            title="Strategic human resource management",
            journal_name="Human Resource Management Journal",
            volume="31",
            issue="2",
            page_range="375-393",
            doi="10.1111/1748-8583.12345",
        )
        result = formatter.format_reference(ref)
        assert "Murphy, C. (2021)" in result
        assert "'Strategic human resource management'" in result
        assert "Human Resource Management Journal" in result
        assert "31(2)" in result
        assert "pp. 375-393" in result
        assert "https://doi.org/10.1111/1748-8583.12345" in result


class TestHarvardWebpages:
    def test_webpage(self, formatter):
        ref = Reference(
            source_type=SourceType.WEBPAGE,
            authors=[Author(surname="World Health Organization", is_corporate=True)],
            year="2023",
            title="Artificial intelligence in health",
            url="https://www.who.int/health-topics/ai",
            accessed_date="19 February 2026",
        )
        result = formatter.format_reference(ref)
        assert "World Health Organization (2023)" in result
        assert "Available at:" in result
        assert "[Accessed 19 February 2026]." in result


class TestHarvardInlineCitations:
    def test_single_author(self, formatter):
        ref = Reference(
            source_type=SourceType.BOOK,
            authors=[Author(surname="Taylor", initials="S.")],
            year="2019",
            title="Test",
        )
        assert formatter.format_inline_citation(ref) == "(Taylor, 2019)"

    def test_two_authors(self, formatter):
        ref = Reference(
            source_type=SourceType.BOOK,
            authors=[
                Author(surname="Cole", initials="G.A."),
                Author(surname="Kelly", initials="P."),
            ],
            year="2020",
            title="Test",
        )
        assert formatter.format_inline_citation(ref) == "(Cole and Kelly, 2020)"

    def test_three_plus_authors(self, formatter):
        ref = Reference(
            source_type=SourceType.BOOK,
            authors=[
                Author(surname="Robbins", initials="S.P."),
                Author(surname="Judge", initials="T.A."),
                Author(surname="Campbell", initials="T.T."),
            ],
            year="2017",
            title="Test",
        )
        assert formatter.format_inline_citation(ref) == "(Robbins et al., 2017)"


class TestHarvardBatch:
    def test_alphabetical_ordering(self, formatter):
        refs = [
            Reference(
                source_type=SourceType.BOOK,
                authors=[Author(surname="Zimmerman", initials="A.")],
                year="2020", title="Z Book",
                place_of_publication="London", publisher="Press",
            ),
            Reference(
                source_type=SourceType.BOOK,
                authors=[Author(surname="Adams", initials="B.")],
                year="2019", title="A Book",
                place_of_publication="London", publisher="Press",
            ),
        ]
        results = formatter.format_batch(refs)
        assert "Adams" in results[0]
        assert "Zimmerman" in results[1]


class TestHarvardThesis:
    def test_thesis(self, formatter):
        ref = Reference(
            source_type=SourceType.THESIS,
            authors=[Author(surname="O'Brien", initials="K.")],
            year="2022",
            title="AI adoption in Irish SMEs",
            thesis_type="PhD thesis",
            institution="National College of Ireland",
        )
        result = formatter.format_reference(ref)
        assert "O'Brien, K. (2022)" in result
        assert "AI adoption in Irish SMEs" in result
        assert "PhD thesis." in result
        assert "National College of Ireland." in result
