"""Tier 1 (engineering) smoke tests — prove the Python framework is wired.

These test the *machinery*, not generated content. See docs/testing-strategy.md.
"""

import pytest

pytestmark = pytest.mark.engineering


def test_package_imports() -> None:
    import mathpdf

    assert mathpdf.__version__ == "0.0.0"


def test_qa_module_exposes_entrypoint() -> None:
    from mathpdf.qa import run_content_qa

    assert callable(run_content_qa)


def test_structural_checks_detect_problems() -> None:
    from mathpdf.qa.structure import run_structural_checks

    bad = r"\documentclass{article}\begin{document} $x = 1 \end{document}"  # missing $ and \end{}
    results = run_structural_checks(bad)
    # Unbalanced inline math should be flagged.
    assert results["inline_math_delimiters"], "expected unbalanced '$' to be detected"


def test_structural_checks_pass_on_valid_source() -> None:
    from mathpdf.qa.structure import run_structural_checks

    good = (
        r"\documentclass{article}"
        r"\begin{document}"
        r"Pythagoras: $a^2 + b^2 = c^2$."
        r"\end{document}"
    )
    results = run_structural_checks(good)
    assert all(not problems for problems in results.values()), results
