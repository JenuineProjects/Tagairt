"""Tagairt CLI - Command-line reference formatter."""

import json
import click
from tagairt.models import Reference, Author, SourceType, FormatStyle
from tagairt.formatters import get_formatter
from tagairt.validators import validate_reference
from tagairt.batch import format_batch_from_json
from tagairt.export import export_bib


def parse_author_string(author_str: str) -> Author:
    """Parse 'Surname, I.' or 'Corporate Name' into Author."""
    if "," in author_str:
        parts = author_str.split(",", 1)
        return Author(surname=parts[0].strip(), initials=parts[1].strip())
    return Author(surname=author_str.strip(), is_corporate=True)


def parse_editor_string(editor_str: str) -> Author:
    """Parse editor string same as author."""
    return parse_author_string(editor_str)


@click.group()
@click.version_option(version="1.0.0", prog_name="Tagairt")
def cli():
    """Tagairt - Reference Formatter for Harvard (NCI), IEEE, and BibTeX."""
    pass


@cli.command()
@click.option("--type", "-t", "source_type", required=True,
              type=click.Choice([s.value for s in SourceType], case_sensitive=False),
              help="Type of source (book, journal_article, etc.)")
@click.option("--format", "-f", "fmt", default="harvard",
              type=click.Choice(["harvard", "ieee", "bibtex"], case_sensitive=False),
              help="Output format style")
@click.option("--author", "-a", multiple=True, help="Author as 'Surname, I.' (repeat for multiple)")
@click.option("--editor", "-e", multiple=True, help="Editor as 'Surname, I.' (repeat for multiple)")
@click.option("--year", "-y", required=True, help="Publication year")
@click.option("--title", required=True, help="Title of the work")
@click.option("--publisher", default=None, help="Publisher name")
@click.option("--place", default=None, help="Place of publication")
@click.option("--edition", default=None, help="Edition number or string")
@click.option("--journal", default=None, help="Journal name")
@click.option("--volume", default=None, help="Volume number")
@click.option("--issue", default=None, help="Issue number")
@click.option("--pages", default=None, help="Page range (e.g., 45-67)")
@click.option("--doi", default=None, help="DOI")
@click.option("--url", default=None, help="URL")
@click.option("--accessed", default=None, help="Access date (e.g., 19 February 2026)")
@click.option("--conference", default=None, help="Conference name")
@click.option("--conference-location", default=None, help="Conference location")
@click.option("--chapter-title", default=None, help="Chapter title (for chapters in edited books)")
@click.option("--thesis-type", default=None, help="Thesis type (PhD thesis, Master's thesis)")
@click.option("--institution", default=None, help="Institution name (for theses)")
@click.option("--platform", default=None, help="Social media platform")
@click.option("--channel", default=None, help="YouTube channel name")
@click.option("--publication-name", default=None, help="Newspaper or blog name")
@click.option("--day-month", default=None, help="Day and month (e.g., 15 March)")
@click.option("--month", default=None, help="Publication month (for IEEE journals)")
def format(source_type, fmt, author, editor, year, title, publisher, place,
           edition, journal, volume, issue, pages, doi, url, accessed,
           conference, conference_location, chapter_title, thesis_type,
           institution, platform, channel, publication_name, day_month, month):
    """Format a single reference."""
    authors = [parse_author_string(a) for a in author]
    editors = [parse_editor_string(e) for e in editor]

    ref = Reference(
        source_type=SourceType(source_type),
        authors=authors,
        editors=editors,
        year=year,
        title=title,
        publisher=publisher,
        place_of_publication=place,
        edition=edition,
        journal_name=journal,
        volume=volume,
        issue=issue,
        page_range=pages,
        doi=doi,
        url=url,
        accessed_date=accessed,
        conference_name=conference,
        conference_location=conference_location,
        chapter_title=chapter_title,
        thesis_type=thesis_type,
        institution=institution,
        platform=platform,
        channel=channel,
        publication_name=publication_name,
        day_month=day_month,
        month=month,
    )

    errors = validate_reference(ref)
    if errors:
        for err in errors:
            click.echo(f"Error: {err}", err=True)
        raise SystemExit(1)

    formatter = get_formatter(FormatStyle(fmt), output_mode="plain")
    result = formatter.format_reference(ref)
    inline = formatter.format_inline_citation(ref)

    click.echo(f"\nFormatted reference ({fmt.upper()}):")
    click.echo(result)
    click.echo(f"\nIn-text citation:")
    click.echo(inline)


@cli.command()
@click.argument("input_file", type=click.Path(exists=True))
@click.option("--format", "-f", "fmt", default="harvard",
              type=click.Choice(["harvard", "ieee", "bibtex"], case_sensitive=False),
              help="Output format style")
@click.option("--output", "-o", default=None, help="Output file path (prints to stdout if not set)")
def batch(input_file, fmt, output):
    """Format multiple references from a JSON file."""
    with open(input_file, "r", encoding="utf-8") as f:
        json_str = f.read()

    result = format_batch_from_json(json_str, FormatStyle(fmt), output_mode="plain")

    if result["errors"]:
        click.echo("Errors:", err=True)
        for err in result["errors"]:
            click.echo(f"  Reference {err['index']}: {', '.join(err['errors'])}", err=True)

    if result["results"]:
        output_text = "\n\n".join(r["formatted"] for r in result["results"]) + "\n"

        if output:
            with open(output, "w", encoding="utf-8") as f:
                f.write(output_text)
            click.echo(f"Formatted {len(result['results'])} references to {output}")
        else:
            click.echo(output_text)


@cli.command()
@click.argument("input_file", type=click.Path(exists=True))
@click.option("--output", "-o", default=None, help="Output .bib file path")
def to_bib(input_file, output):
    """Convert references from JSON to a .bib file."""
    with open(input_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    if not isinstance(data, list):
        data = [data]

    from tagairt.batch import parse_reference_from_dict
    refs = [parse_reference_from_dict(item) for item in data]
    bib_content = export_bib(refs)

    if output:
        with open(output, "w", encoding="utf-8") as f:
            f.write(bib_content)
        click.echo(f"Exported {len(refs)} references to {output}")
    else:
        click.echo(bib_content)


if __name__ == "__main__":
    cli()
