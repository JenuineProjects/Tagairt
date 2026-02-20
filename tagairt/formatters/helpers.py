"""Shared formatting utilities for all formatters."""

import re
from datetime import datetime
from tagairt.models import Author


def normalize_date(date_str: str) -> str:
    """Convert date from dd/mm/yy or dd/mm/yyyy to 'dd Month yyyy' format.

    Accepts:
      - '03/04/2025' -> '3 April 2025'
      - '03/04/25'   -> '3 April 2025'
      - '3/4/2025'   -> '3 April 2025'
      - '15-01-2024' -> '15 January 2024'
      - Already text like '3 April 2025' -> passed through unchanged
    """
    if not date_str:
        return date_str

    date_str = date_str.strip()

    # Try dd/mm/yyyy or dd/mm/yy (also with - separator)
    for fmt in ("%d/%m/%Y", "%d/%m/%y", "%d-%m-%Y", "%d-%m-%y"):
        try:
            dt = datetime.strptime(date_str, fmt)
            # Use %-d on Unix, %#d on Windows for day without leading zero
            day = dt.day
            month = dt.strftime("%B")
            year = dt.year
            return f"{day} {month} {year}"
        except ValueError:
            continue

    # Already in text format or unrecognised - return as-is
    return date_str


def format_authors_harvard(authors: list[Author]) -> str:
    """Format authors for Harvard style: Surname, I., Surname, I. and Surname, I."""
    if not authors:
        return ""
    if authors[0].is_corporate:
        return authors[0].surname

    parts = []
    for a in authors:
        if a.is_corporate:
            parts.append(a.surname)
        elif a.initials:
            parts.append(f"{a.surname}, {a.initials}")
        else:
            parts.append(a.surname)

    if len(parts) == 1:
        return parts[0]
    elif len(parts) == 2:
        return f"{parts[0]} and {parts[1]}"
    else:
        return ", ".join(parts[:-1]) + f" and {parts[-1]}"


def format_editors_harvard(editors: list[Author]) -> str:
    """Format editors for Harvard: Surname, I. (ed.) or (eds.)."""
    if not editors:
        return ""

    suffix = "(eds.)" if len(editors) > 1 else "(ed.)"
    parts = []
    for e in editors:
        if e.is_corporate:
            parts.append(e.surname)
        elif e.initials:
            parts.append(f"{e.surname}, {e.initials}")
        else:
            parts.append(e.surname)

    if len(parts) == 1:
        names = parts[0]
    elif len(parts) == 2:
        names = f"{parts[0]} and {parts[1]}"
    else:
        names = ", ".join(parts[:-1]) + f" and {parts[-1]}"

    return f"{names} {suffix}"


def format_authors_ieee(authors: list[Author]) -> str:
    """Format authors for IEEE style: I. Surname, I. Surname, and I. Surname."""
    if not authors:
        return ""
    if authors[0].is_corporate:
        return authors[0].surname

    parts = []
    for a in authors:
        if a.is_corporate:
            parts.append(a.surname)
        elif a.initials:
            parts.append(f"{a.initials} {a.surname}")
        else:
            parts.append(a.surname)

    if len(parts) == 1:
        return parts[0]
    elif len(parts) == 2:
        return f"{parts[0]} and {parts[1]}"
    else:
        return ", ".join(parts[:-1]) + f", and {parts[-1]}"


def format_editors_ieee(editors: list[Author]) -> str:
    """Format editors for IEEE: I. Surname, Ed. or Eds."""
    if not editors:
        return ""

    suffix = "Eds." if len(editors) > 1 else "Ed."
    parts = []
    for e in editors:
        if e.is_corporate:
            parts.append(e.surname)
        elif e.initials:
            parts.append(f"{e.initials} {e.surname}")
        else:
            parts.append(e.surname)

    if len(parts) == 1:
        names = parts[0]
    elif len(parts) == 2:
        names = f"{parts[0]} and {parts[1]}"
    else:
        names = ", ".join(parts[:-1]) + f", and {parts[-1]}"

    return f"{names}, {suffix}"


def format_authors_bibtex(authors: list[Author]) -> str:
    """Format authors for BibTeX: Surname, First and Surname, First."""
    if not authors:
        return ""
    if authors[0].is_corporate:
        return "{" + authors[0].surname + "}"

    parts = []
    for a in authors:
        if a.is_corporate:
            parts.append("{" + a.surname + "}")
        elif a.initials:
            parts.append(f"{a.surname}, {a.initials}")
        else:
            parts.append(a.surname)

    return " and ".join(parts)


def format_inline_harvard(authors: list[Author], year: str) -> str:
    """Format Harvard in-text citation: (Author, Year) or (Author et al., Year)."""
    if not authors:
        return f"({year})"

    if authors[0].is_corporate:
        name = authors[0].surname
    elif len(authors) == 1:
        name = authors[0].surname
    elif len(authors) == 2:
        name = f"{authors[0].surname} and {authors[1].surname}"
    else:
        name = f"{authors[0].surname} et al."

    return f"({name}, {year})"


def format_inline_ieee(number: int, page: str = None) -> str:
    """Format IEEE in-text citation: [1] or [1, p. 45]."""
    if page:
        return f"[{number}, p. {page}]"
    return f"[{number}]"


def extract_doi_number(doi: str) -> str:
    """Extract the raw DOI number, stripping any URL prefix.

    Accepts both '10.3389/fpsyt.2025.1574301' and
    'https://doi.org/10.3389/fpsyt.2025.1574301'.
    """
    if not doi:
        return ""
    doi = doi.strip()
    for prefix in ["https://doi.org/", "http://doi.org/", "https://dx.doi.org/", "http://dx.doi.org/"]:
        if doi.lower().startswith(prefix.lower()):
            return doi[len(prefix):]
    return doi


def format_doi_as_url(doi: str) -> str:
    """Format DOI as full URL for Harvard style: https://doi.org/..."""
    number = extract_doi_number(doi)
    if not number:
        return ""
    return f"https://doi.org/{number}"


def format_doi_ieee(doi: str) -> str:
    """Format DOI for IEEE style: doi: 10.xxxx/..."""
    number = extract_doi_number(doi)
    if not number:
        return ""
    return f"doi: {number}."


def add_trailing_punctuation(text: str, punct: str = ".") -> str:
    """Add punctuation after text, avoiding double punctuation."""
    if text and text[-1] in ".!?":
        return text
    return text + punct


def italicize(text: str, mode: str = "html") -> str:
    """Wrap text in italics markup."""
    if mode == "html":
        return f"<i>{text}</i>"
    elif mode == "plain":
        return text
    return text


def format_edition(edition: str) -> str:
    """Format edition string: '3' -> '3rd edn.' or pass through if already formatted."""
    if not edition:
        return ""
    edition = edition.strip().rstrip(".")
    if edition.lower().endswith("edn") or edition.lower().endswith("edition"):
        return f"{edition}."
    # If it's just a number, add ordinal suffix
    try:
        n = int(edition)
        if n == 1:
            return ""  # 1st editions are omitted
        suffix = {1: "st", 2: "nd", 3: "rd"}.get(n % 10 if n % 100 not in (11, 12, 13) else 0, "th")
        return f"{n}{suffix} edn."
    except ValueError:
        return f"{edition} edn."


IEEE_MONTH_ABBREV = {
    "January": "Jan.", "February": "Feb.", "March": "Mar.",
    "April": "Apr.", "May": "May", "June": "June",
    "July": "July", "August": "Aug.", "September": "Sept.",
    "October": "Oct.", "November": "Nov.", "December": "Dec.",
}


def abbreviate_month(month: str) -> str:
    """Abbreviate month name for IEEE style."""
    if not month:
        return ""
    return IEEE_MONTH_ABBREV.get(month, month)
