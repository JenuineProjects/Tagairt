"""Flask route handlers for Tagairt web UI."""

import json
from flask import Blueprint, render_template, request, jsonify
from werkzeug.datastructures import MultiDict
from tagairt.models import Reference, Author, SourceType, FormatStyle
from tagairt.formatters import get_formatter
from tagairt.validators import validate_reference
from tagairt.batch import parse_reference_from_dict
from tagairt.export import export_bib
from tagairt.formatters.helpers import normalize_date

bp = Blueprint("main", __name__)

SOURCE_TYPE_CHOICES = [
    ("book", "Book"),
    ("edited_book", "Edited Book"),
    ("chapter_in_edited_book", "Chapter in Edited Book"),
    ("ebook", "eBook"),
    ("journal_article", "Journal Article"),
    ("conference_paper", "Conference Paper"),
    ("webpage", "Webpage"),
    ("document_from_webpage", "Document from Webpage"),
    ("online_news", "Online News Article"),
    ("blog", "Blog Post"),
    ("dataset", "Dataset"),
    ("thesis", "Thesis / Dissertation"),
    ("social_media", "Social Media Post"),
    ("online_video", "Online Video"),
]

FORMAT_CHOICES = [
    ("harvard", "Harvard (NCI)"),
    ("ieee", "IEEE"),
    ("bibtex", "BibTeX"),
]

# Fields to show/hide per source type
SOURCE_TYPE_FIELDS = {
    "book": ["authors", "year", "title", "edition", "publisher", "place_of_publication"],
    "edited_book": ["authors", "year", "chapter_title", "editors", "title", "edition",
                     "publisher", "place_of_publication", "page_range"],
    "chapter_in_edited_book": ["authors", "year", "chapter_title", "editors", "title", "edition",
                                "publisher", "place_of_publication", "page_range"],
    "ebook": ["authors", "year", "title", "edition", "publisher", "place_of_publication", "url", "accessed_date"],
    "journal_article": ["authors", "year", "title", "journal_name", "volume", "issue",
                         "page_range", "doi", "url", "accessed_date", "month"],
    "conference_paper": ["authors", "year", "title", "conference_name", "conference_location",
                          "conference_date", "page_range", "doi"],
    "webpage": ["authors", "year", "title", "publication_name", "url", "accessed_date"],
    "document_from_webpage": ["authors", "year", "title", "url", "accessed_date"],
    "online_news": ["authors", "year", "title", "publication_name", "day_month", "url", "accessed_date"],
    "blog": ["authors", "year", "title", "publication_name", "day_month", "url", "accessed_date"],
    "dataset": ["authors", "year", "title", "dataset_version", "distributor", "url"],
    "thesis": ["authors", "year", "title", "thesis_type", "institution"],
    "social_media": ["authors", "year", "title", "platform", "post_date", "url", "accessed_date"],
    "online_video": ["authors", "year", "title", "channel", "url", "accessed_date"],
}


def build_reference_from_form(form) -> Reference:
    """Build a Reference from form data."""
    source_type = SourceType(form.get("source_type", "book"))

    # Parse authors
    authors = []
    author_surnames = form.getlist("author_surname[]")
    author_initials = form.getlist("author_initials[]")
    author_corporate = form.getlist("author_corporate[]")

    for i, surname in enumerate(author_surnames):
        if surname.strip():
            initials = author_initials[i].strip() if i < len(author_initials) else ""
            is_corp = str(i) in author_corporate
            authors.append(Author(surname=surname.strip(), initials=initials, is_corporate=is_corp))

    # Parse editors
    editors = []
    editor_surnames = form.getlist("editor_surname[]")
    editor_initials = form.getlist("editor_initials[]")

    for i, surname in enumerate(editor_surnames):
        if surname.strip():
            initials = editor_initials[i].strip() if i < len(editor_initials) else ""
            editors.append(Author(surname=surname.strip(), initials=initials))

    return Reference(
        source_type=source_type,
        authors=authors,
        editors=editors,
        year=form.get("year", "").strip() or None,
        title=form.get("title", "").strip() or None,
        edition=form.get("edition", "").strip() or None,
        publisher=form.get("publisher", "").strip() or None,
        place_of_publication=form.get("place_of_publication", "").strip() or None,
        chapter_title=form.get("chapter_title", "").strip() or None,
        page_range=form.get("page_range", "").strip() or None,
        url=form.get("url", "").strip() or None,
        accessed_date=normalize_date(form.get("accessed_date", "").strip()) or None,
        journal_name=form.get("journal_name", "").strip() or None,
        volume=form.get("volume", "").strip() or None,
        issue=form.get("issue", "").strip() or None,
        doi=form.get("doi", "").strip() or None,
        conference_name=form.get("conference_name", "").strip() or None,
        conference_location=form.get("conference_location", "").strip() or None,
        thesis_type=form.get("thesis_type", "").strip() or None,
        institution=form.get("institution", "").strip() or None,
        platform=form.get("platform", "").strip() or None,
        post_date=normalize_date(form.get("post_date", "").strip()) or None,
        channel=form.get("channel", "").strip() or None,
        dataset_version=form.get("dataset_version", "").strip() or None,
        distributor=form.get("distributor", "").strip() or None,
        publication_name=form.get("publication_name", "").strip() or None,
        day_month=form.get("day_month", "").strip() or None,
        month=form.get("month", "").strip() or None,
    )


@bp.route("/", methods=["GET", "POST"])
def index():
    result = None
    inline = None
    errors = None
    form_data = MultiDict()

    if request.method == "POST":
        form_data = request.form
        ref = build_reference_from_form(request.form)
        errors = validate_reference(ref)

        if not errors:
            fmt = FormatStyle(request.form.get("format_style", "harvard"))
            formatter = get_formatter(fmt, output_mode="html")
            result = formatter.format_reference(ref)
            inline = formatter.format_inline_citation(ref)

    return render_template(
        "index.html",
        result=result,
        inline=inline,
        errors=errors,
        form_data=form_data,
        source_types=SOURCE_TYPE_CHOICES,
        format_choices=FORMAT_CHOICES,
        source_type_fields=json.dumps(SOURCE_TYPE_FIELDS),
    )


@bp.route("/batch", methods=["GET", "POST"])
def batch():
    return render_template(
        "batch.html",
        source_types=SOURCE_TYPE_CHOICES,
        format_choices=FORMAT_CHOICES,
        source_type_fields=json.dumps(SOURCE_TYPE_FIELDS),
    )


@bp.route("/api/format", methods=["POST"])
def api_format():
    """JSON API endpoint for formatting a single reference."""
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400

    try:
        ref = parse_reference_from_dict(data)
        errors = validate_reference(ref)
        if errors:
            return jsonify({"errors": errors}), 400

        fmt = FormatStyle(data.get("format_style", "harvard"))
        formatter = get_formatter(fmt, output_mode="html")
        result = formatter.format_reference(ref)
        inline = formatter.format_inline_citation(ref)

        return jsonify({"reference": result, "inline": inline})
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@bp.route("/api/batch", methods=["POST"])
def api_batch():
    """JSON API endpoint for formatting multiple references."""
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400

    refs_data = data.get("references", [])
    fmt = FormatStyle(data.get("format_style", "harvard"))
    formatter = get_formatter(fmt, output_mode="html")

    results = []
    errors = []
    valid_refs = []

    for i, item in enumerate(refs_data):
        try:
            ref = parse_reference_from_dict(item)
            validation_errors = validate_reference(ref)
            if validation_errors:
                errors.append({"index": i, "errors": validation_errors})
            else:
                valid_refs.append(ref)
        except Exception as e:
            errors.append({"index": i, "errors": [str(e)]})

    formatted = formatter.format_batch(valid_refs)
    for ref, text in zip(valid_refs, formatted):
        results.append({
            "formatted": text,
            "inline": formatter.format_inline_citation(ref),
        })

    return jsonify({"results": results, "errors": errors})


@bp.route("/api/export/bib", methods=["POST"])
def api_export_bib():
    """Generate and return a .bib file."""
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400

    refs_data = data.get("references", [])
    refs = []
    for item in refs_data:
        try:
            refs.append(parse_reference_from_dict(item))
        except Exception:
            continue

    bib_content = export_bib(refs)
    return jsonify({"bib": bib_content})
