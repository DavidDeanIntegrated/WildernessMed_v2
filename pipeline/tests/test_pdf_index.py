from wmed.review.pdf_index import page_lines, with_pdf_index


def test_page_footer_stays_on_its_own_page():
    pages = ['\nDose\n85\n', '', ' Dose\n86\n']
    assert page_lines('Dose\n85\n\n Dose\n86', pages, 5) == [(1, 5, 6), (3, 8, 9)]


def test_repeated_page_contents_and_failed_alignment():
    assert page_lines('A\nA', ['A', 'A'], 1) == [(1, 1, 1), (2, 2, 2)]
    assert not page_lines('A\nB', ['A', 'C'], 1)
    assert not page_lines('A\nB', ['A'], 1)


def test_non_pdf_and_abbreviated_sources_unchanged(tmp_path):
    raw = '<source id="abc" tier="2" representation="lead">\nTitle: Test\n---\nx\n</source>'
    assert with_pdf_index(raw, tmp_path, {'abc': 'x'}) == raw


def test_navigation_is_outside_quotable_text(tmp_path, monkeypatch):
    from types import SimpleNamespace
    import pypdf
    folder = tmp_path / "abc"
    folder.mkdir()
    (folder / "source.pdf").write_bytes(b"%PDF")
    (folder / "metadata.json").write_text('{"source_id":"abc","title":"Example"}')
    pages = [SimpleNamespace(extract_text=lambda: "Original\n85"),
             SimpleNamespace(extract_text=lambda: "New page\n86")]
    monkeypatch.setattr(pypdf, 'PdfReader', lambda _: SimpleNamespace(pages=pages))
    body = "Original\n85\nNew page\n86"
    raw = '<source id="abc" tier="2" representation="full">\nTitle: Test\n---\n' + body + '\n</source>'
    indexed = with_pdf_index(raw, tmp_path, {'abc': body})
    assert indexed.startswith(raw + '\n')
    assert 'abc  1=4-5  2=6-7' in indexed[len(raw):]
    assert with_pdf_index(raw, tmp_path, {'abc': 'different text'}) == raw
    lead = raw.replace('representation="full"', 'representation="lead"')
    assert with_pdf_index(lead, tmp_path, {'abc': body}) == lead
