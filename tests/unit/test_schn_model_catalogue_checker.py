from __future__ import annotations

from email.message import Message
from io import BytesIO
from pathlib import Path

import pytest
from scripts.check_schn_model_catalogue import (
    USER_AGENT,
    CatalogueRow,
    CliArgs,
    Link,
    LinkParser,
    candidate_pdf_links,
    fetch_html,
    match_model,
    normalise,
    parse_args,
)

SOURCE_PAGE = (
    "https://www.schn.health.nsw.gov.au/"
    "nsw-state-scope-clinical-practice-unit/model-scopes-paediatric"
)


def model_row(*, specialty: str, status: str, model_id: str) -> CatalogueRow:
    return {
        "model_id": model_id,
        "category": "Paediatric",
        "specialty": specialty,
        "status": status,
        "authoritative_listing_url": SOURCE_PAGE,
        "document_url": "",
        "verified": "2026-09-10",
    }


def test_candidate_links_are_pdf_model_links_and_are_deduplicated() -> None:
    parser = LinkParser()
    parser.feed(
        """
        <html><body>
          <a href="/files/Final%20Model%20SoCP%20for%20Clinical%20Genetics.pdf">
            Clinical Genetics
          </a>
          <a href="/files/Final%20Model%20SoCP%20for%20Clinical%20Genetics.pdf">
            duplicate link
          </a>
          <a href="/files/unrelated-guideline.pdf">Unrelated guideline</a>
          <a href="/files/microscope.pdf">Equipment guide</a>
          <a href="/files/SoCP_Dental.html">Dental scope</a>
          <a href="/model-page">General Paediatrics</a>
        </body></html>
        """
    )

    links = candidate_pdf_links(parser, SOURCE_PAGE)
    assert links == [
        Link(
            href=(
                "https://www.schn.health.nsw.gov.au/files/"
                "Final%20Model%20SoCP%20for%20Clinical%20Genetics.pdf"
            ),
            text="Clinical Genetics",
        )
    ]


def test_final_model_requires_one_conservative_link_match() -> None:
    row = model_row(
        specialty="Clinical Genetics (including Paediatric Clinical Genetics)",
        status="Final",
        model_id="SCHN-P-001",
    )
    links = [
        Link(
            href="https://www.schn.health.nsw.gov.au/files/clinical-genetics.pdf",
            text="Clinical Genetics including Paediatric Clinical Genetics",
        )
    ]

    result = match_model(row, SOURCE_PAGE, links, "Clinical Genetics")
    assert result.result == "matched-final"
    assert result.match_count == 1
    assert result.discovered_url == links[0].href


def test_under_review_title_is_not_treated_as_a_final_model() -> None:
    row = model_row(
        specialty="General Practice",
        status="Under review after consultation",
        model_id="SCHN-R-001",
    )

    result = match_model(
        row,
        SOURCE_PAGE,
        [],
        "Models under review after consultation: General Practice",
    )
    assert result.result == "under-review-present-without-final-link"
    assert result.discovered_url is None


def test_missing_and_ambiguous_final_links_fail_closed() -> None:
    row = model_row(
        specialty="General Paediatrics",
        status="Final",
        model_id="SCHN-P-003",
    )
    missing = match_model(row, SOURCE_PAGE, [], "General Paediatrics")
    ambiguous = match_model(
        row,
        SOURCE_PAGE,
        [
            Link(href="https://example.test/one.pdf", text="General Paediatrics"),
            Link(href="https://example.test/two.pdf", text="General Paediatrics"),
        ],
        "General Paediatrics",
    )

    assert missing.result == "missing-final-link"
    assert ambiguous.result == "ambiguous-final-link"
    assert ambiguous.discovered_url is None


def test_scope_markers_can_appear_in_the_title_or_filename() -> None:
    parser = LinkParser()
    parser.feed(
        '<a href="/files/SoCP_Dental.PDF">Dental</a>'
        '<a href="/files/paediatric.pdf">Model Scopes</a>'
    )

    assert [link.text for link in candidate_pdf_links(parser, SOURCE_PAGE)] == [
        "Dental",
        "Model Scopes",
    ]


def test_normalisation_preserves_specialty_levels_and_removes_versions() -> None:
    value = "Final Model SoCP for Obstetrics & Gynaecology Level 2 v1.2.pdf"
    assert normalise(value) == "obstetrics and gynaecology level 2"


def test_normalisation_removes_document_noise_without_erasing_specialty() -> None:
    value = "Final Model SoCP for Obstetrics & Gynaecology v1.2 - 26 Sep 2023.pdf"
    assert normalise(value) == "obstetrics and gynaecology 26 sep"
    assert normalise("Obstetrics & Gynaecology 1 2") == "obstetrics and gynaecology 1 2"


def test_scope_markers_are_whole_words_before_noise_removal() -> None:
    parser = LinkParser()
    parser.feed(
        '<a href="/files/final.pdf">Scope of practice for Clinical Genetics</a>'
        '<a href="/files/microscope.pdf">Other document</a>'
        '<a href="/files/SoCP.pdf">Final model</a>'
    )
    links = candidate_pdf_links(parser, SOURCE_PAGE)
    assert len(links) == 2
    row = model_row(specialty="Clinical Genetics", status="Final", model_id="fixture")
    result = match_model(row, SOURCE_PAGE, links, "")
    assert result.result == "matched-final"
    assert result.discovered_url == "https://www.schn.health.nsw.gov.au/files/final.pdf"
    # A generic document has no specialty after normalisation.
    generic = match_model(row, SOURCE_PAGE, links[1:], "")
    assert generic.result == "missing-final-link"
    assert generic.discovered_url is None


def test_only_registered_catalogue_pages_are_fetched() -> None:
    with pytest.raises(ValueError, match="registered listing"):
        fetch_html("https://example.invalid/other", 1)


@pytest.mark.parametrize("mime", ["text/html", "application/xhtml+xml", "text/plain"])
def test_listing_request_and_decoding(
    monkeypatch: pytest.MonkeyPatch, mime: str
) -> None:
    class Listing(BytesIO):
        headers: Message

    body = Listing("Santé".encode("latin-1"))
    body.headers = Message()
    body.headers["Content-Type"] = f"{mime}; charset=iso-8859-1"

    class ListingOpener:
        addheaders: list[tuple[str, str]]

        def open(self, url: str, *, timeout: int) -> Listing:
            assert url == SOURCE_PAGE
            assert timeout == 15
            assert dict(self.addheaders) == {
                "User-Agent": USER_AGENT,
                "Accept": "text/html,application/xhtml+xml",
            }
            return body

    monkeypatch.setattr(
        "scripts.check_schn_model_catalogue.build_opener", ListingOpener
    )
    if mime == "text/plain":
        with pytest.raises(ValueError, match="Unexpected content type"):
            fetch_html(SOURCE_PAGE, 15)
    else:
        assert fetch_html(SOURCE_PAGE, 15) == "Santé"
    assert body.closed


def test_catalogue_cli_preserves_default_and_offline_arguments(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    output = Path("report.json")
    argv = ["catalogue", "--output", str(output)]
    monkeypatch.setattr("sys.argv", argv)
    assert parse_args() == CliArgs(output, None, 30, strict=False)
    fixtures = Path("listings")
    monkeypatch.setattr(
        "sys.argv",
        [
            *argv,
            "--html-directory",
            str(fixtures),
            "--timeout-seconds",
            "8",
            "--strict",
        ],
    )
    assert parse_args() == CliArgs(output, fixtures, 8, strict=True)
