"""Plain text of the optional profile fields (spec 11 HM-PROF-001, §11.10; DEC-064 item 6)."""

from app.modules.profile.fields import clean

RLO, PDF, LRI, PDI = chr(0x202E), chr(0x202C), chr(0x2066), chr(0x2069)
NL, CR, TAB = chr(10), chr(13), chr(9)


def test_bidi_and_control_characters_never_reach_the_profile() -> None:
    assert clean(f"{RLO}Quỷ Đỏ{PDF}", multiline=False) == "Quỷ Đỏ"
    assert clean(f"Số{TAB}7{chr(0)}{LRI}x{PDI}", multiline=False) == "Số 7 x"


def test_text_is_stored_in_nfc() -> None:
    decomposed = "Vie" + chr(0x0302) + chr(0x0323) + "t"  # e + circumflex + dot below
    assert clean(decomposed, multiline=False) == "Việt"


def test_one_line_fields_fold_breaks_and_runs_of_spaces() -> None:
    assert clean(f"  Những{NL}năm   90{CR}{NL} ", multiline=False) == "Những năm 90"


def test_the_bio_keeps_line_breaks_with_at_most_one_empty_line() -> None:
    raw = f" Dòng một  {CR}{NL}{CR}{NL}{CR}{NL}{CR}{NL}  Dòng hai{chr(0x2028)}Dòng ba "
    assert clean(raw, multiline=True) == f"Dòng một{NL}{NL}Dòng hai{NL}Dòng ba"


def test_an_empty_value_clears_the_field() -> None:
    for blank in ("", "   ", f"{NL}{TAB}", RLO + PDF):
        assert clean(blank, multiline=True) is None
