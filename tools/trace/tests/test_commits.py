from hangmu_trace.commits import problems


def test_valid_messages_pass() -> None:
    assert problems("docs(spec): import the spec\n\nbody\n") == []
    assert problems("feat(core): add audit\n\nbody\n\nRefs: HM-GOV-010\n") == []
    assert (
        problems("fix(trace): read bullets\n\nRefs: HM-PROC-001, AC-AUTH-01, TC-AUTH-001\n") == []
    )
    assert problems("Merge branch 'feat/x'") == []


def test_feat_and_fix_need_refs_footer() -> None:
    assert "need a footer" in problems("feat(core): add audit\n\nno refs here\n")[0]
    assert "need a footer" in problems("fix: patch\n\nRefs: TC-AUTH-001\n")[0]


def test_header_rules() -> None:
    assert "Conventional Commit" in problems("Added stuff")[0]
    assert "Conventional Commit" in problems("feature(core): x")[0]
    long_header = "docs: " + "x" * 100
    assert any("longer than" in p for p in problems(long_header))
