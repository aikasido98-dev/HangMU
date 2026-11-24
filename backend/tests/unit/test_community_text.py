"""Text of posts and comments (spec 12 R1, R2, HM-COMM-116; DEC-065 items 3 and 13)."""

from app.modules.community.text import has_link, normalize

RLO, PDF = chr(0x202E), chr(0x202C)
NL, CR, TAB = chr(10), chr(13), chr(9)


def test_r1_text_is_nfc_and_trimmed_with_line_breaks_kept() -> None:
    decomposed = "Vie" + chr(0x0302) + chr(0x0323) + "t"
    raw = f"  {decomposed} Nam{CR}{NL}{CR}{NL}Dòng hai{TAB}x  "
    assert normalize(raw) == f"Việt Nam{NL}{NL}Dòng hai{TAB}x"


def test_bidi_and_control_characters_are_dropped() -> None:
    assert normalize(f"{RLO}abc{PDF} {chr(0)}def{chr(7)}") == "abc def"


def test_hm_comm_116_only_http_and_https_links_count() -> None:
    assert has_link("Xem https://example.vn/tin nhé")
    assert has_link("HTTP://EXAMPLE.VN")
    assert not has_link("Không có link, chỉ example.vn và ftp://x")
    assert not has_link("ahttps://x")  # inside a word


def test_nfc_comes_after_the_removals() -> None:
    assert normalize("Cafe" + RLO + chr(0x0301)) == "Caf" + chr(0x00E9)


def test_a_text_with_nothing_visible_is_empty() -> None:
    zero_width, joiner, no_break = chr(0x200B), chr(0x2060), chr(0x00A0)
    assert normalize(f" {zero_width}{joiner} {no_break} ") == ""
    assert normalize(f"{zero_width}Hi") == f"{zero_width}Hi"  # kept when something shows
