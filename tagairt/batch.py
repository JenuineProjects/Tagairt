"""Batch processing for multiple references."""

import json
from tagairt.models import Reference, Author, SourceType, FormatStyle
from tagairt.formatters import get_formatter
from tagairt.formatters.helpers import normalize_date
from tagairt.validators import validate_reference


def parse_reference_from_dict(data: dict) -> Reference:
    """Create a Reference from a dictionary (JSON input)."""
    source_type = SourceType(data["source_type"])

    authors = []
    for a in data.get("authors", []):
        if isinstance(a, str):
            # Parse "Surname, I." format
            parts = a.split(",", 1)
            surname = parts[0].strip()
            initials = parts[1].strip() if len(parts) > 1 else ""
            authors.append(Author(surname=surname, initials=initials))
        elif isinstance(a, dict):
            authors.append(Author(
                surname=a.get("surname", ""),
                initials=a.get("initials", ""),
                is_corporate=a.get("is_corporate", False),
            ))

    editors = []
    for e in data.get("editors", []):
        if isinstance(e, str):
            parts = e.split(",", 1)
            surname = parts[0].strip()
            initials = parts[1].strip() if len(parts) > 1 else ""
            editors.append(Author(surname=surname, initials=initials))
        elif isinstance(e, dict):
            editors.append(Author(
                surname=e.get("surname", ""),
                initials=e.get("initials", ""),
                is_corporate=e.get("is_corporate", False),
            ))

    return Reference(
        source_type=source_type,
        authors=authors,
        editors=editors,
        year=data.get("year"),
        title=data.get("title"),
        edition=data.get("edition"),
        publisher=data.get("publisher"),
        place_of_publication=data.get("place_of_publication"),
        chapter_title=data.get("chapter_title"),
        page_range=data.get("page_range"),
        url=data.get("url"),
        accessed_date=normalize_date(data.get("accessed_date", "")),
        journal_name=data.get("journal_name"),
        volume=data.get("volume"),
        issue=data.get("issue"),
        doi=data.get("doi"),
        conference_name=data.get("conference_name"),
        conference_location=data.get("conference_location"),
        conference_date=data.get("conference_date"),
        thesis_type=data.get("thesis_type"),
        institution=data.get("institution"),
        platform=data.get("platform"),
        post_date=normalize_date(data.get("post_date", "")),
        channel=data.get("channel"),
        dataset_version=data.get("dataset_version"),
        distributor=data.get("distributor"),
        publication_name=data.get("publication_name"),
        day_month=data.get("day_month"),
        month=data.get("month"),
    )


def format_batch_from_json(json_str: str, style: FormatStyle, output_mode: str = "html") -> dict:
    """Parse JSON array of references and format them all.

    Returns dict with 'results' list and 'errors' list.
    """
    data = json.loads(json_str)
    if not isinstance(data, list):
        data = [data]

    results = []
    errors = []

    formatter = get_formatter(style, output_mode=output_mode)

    refs = []
    for i, item in enumerate(data):
        try:
            ref = parse_reference_from_dict(item)
            validation_errors = validate_reference(ref)
            if validation_errors:
                errors.append({"index": i, "errors": validation_errors})
            else:
                refs.append(ref)
        except Exception as e:
            errors.append({"index": i, "errors": [str(e)]})

    formatted = formatter.format_batch(refs)
    for ref, text in zip(refs, formatted):
        results.append({
            "formatted": text,
            "inline": formatter.format_inline_citation(ref),
        })

    return {"results": results, "errors": errors}
