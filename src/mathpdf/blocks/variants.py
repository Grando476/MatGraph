"""One comparison round: variant fragments → per-variant gates → one shuffled A–E comparison PDF.

Layout of a round (under the gitignored ``build/``)::

    build/compare/<stem>/<block>/round-<N>/
        v1/seed.md  v1/block.tex  v1/block.answers.json   (one dir per variant, v1..v5)
        ...
        round.json        manifest: letter -> variant map, per-variant gate results
        comparison.tex    cover + "Wariant A..E" in shuffled order
        comparison.pdf

A variant is a **fragment**: the body of one block, starting at ``\\section{...}``, using only
MatGraph environments, no preamble. It is gated alone (wrapped in a minimal MatGraph document)
before the human sees it, so a broken draft never costs the human's attention.

Compiles run **sequentially**: one MatGraph lualatex compile peaks at ~800 MB, and five at once
crashed the WSL VM (2026-10-04). Subagents writing variants must not compile either.
"""

from __future__ import annotations

import json
import random
import re
import string
from dataclasses import asdict, dataclass, field
from pathlib import Path

from mathpdf.qa.report import run_content_qa
from mathpdf.qa.verify_answers import AnswersValidationError, verify_answers_file

VARIANT_COUNT = 5
LETTERS = string.ascii_uppercase[:VARIANT_COUNT]
FRAGMENT = "block.tex"
SIDECAR = "block.answers.json"
SEED_FILE = "seed.md"
MANIFEST = "round.json"

_ANSWER_TAG_RE = re.compile(r"^%\s*answers:\s*(\S+)", re.MULTILINE)
_PROBLEM_RE = re.compile(r"\\begin\{problem\}")
_FORBIDDEN_IN_FRAGMENT = (r"\documentclass", r"\begin{document}", r"\end{document}", r"\mgchapter")

# "Higher temperature" without a temperature knob: every variant gets its own random nudges, the
# same brief, and no view of the others. The nudges are soft — no variant is assigned a strategy.
_OPENINGS = (
    "Open however feels most natural to you for this block.",
    "Consider opening with a concrete number before any rule.",
    "Consider opening with a question a student would actually ask.",
    "Consider opening with the shortest possible statement of the idea.",
    "Consider opening with something the student can see (a picture, a table, a pattern).",
)


@dataclass
class VariantGate:
    variant: str
    ok: bool
    problems: list[str] = field(default_factory=list)


def round_dir(build_root: Path, stem: str, block: str, round_no: int) -> Path:
    return build_root / "compare" / stem / block / f"round-{round_no}"


def next_round_no(build_root: Path, stem: str, block: str) -> int:
    base = build_root / "compare" / stem / block
    taken = [int(p.name.split("-")[1]) for p in base.glob("round-*") if p.name.split("-")[1].isdigit()]
    return max(taken, default=0) + 1


def make_seed(rng: random.Random) -> str:
    """A variation seed: a token, fresh example numbers, a soft opening nudge."""
    token = "".join(rng.choices(string.ascii_lowercase + string.digits, k=8))
    numbers = sorted(rng.sample(range(12, 400), 4))
    return (
        f"seed: {token}\n"
        f"- Build your examples around numbers like {', '.join(map(str, numbers))} "
        "(adapt freely; avoid the numbers in the existing document).\n"
        f"- {rng.choice(_OPENINGS)}\n"
        "- Commit fully to your own take: make bold choices rather than the safest average.\n"
    )


def create_round(build_root: Path, stem: str, block: str, *, rng: random.Random | None = None) -> Path:
    """Create the next round dir with v1..v5, each holding its own seed."""
    rng = rng or random.Random()
    rdir = round_dir(build_root, stem, block, next_round_no(build_root, stem, block))
    for i in range(1, VARIANT_COUNT + 1):
        vdir = rdir / f"v{i}"
        vdir.mkdir(parents=True)
        seed = make_seed(rng)
        (vdir / SEED_FILE).write_text(f"{seed}variant: v{i}\n", encoding="utf-8")
    return rdir


def read_seed(vdir: Path) -> str:
    """The seed token of a variant: the value of the ``seed:`` line in its seed file, wherever it is."""
    for line in (vdir / SEED_FILE).read_text(encoding="utf-8").splitlines():
        if line.startswith("seed:"):
            return line.removeprefix("seed:").strip()
    raise ValueError(f"no 'seed:' line in {vdir / SEED_FILE}")


def wrap_fragment(fragment: str, title: str) -> str:
    """A minimal standalone MatGraph document around one block fragment."""
    return (
        "\\documentclass{matgraph}\n\\begin{document}\n"
        f"\\mgchapter{{{title}}}\n\n{fragment.strip()}\n\n\\end{{document}}\n"
    )


def check_fragment_shape(fragment: str) -> list[str]:
    """Static contract of a fragment (no preamble, starts at a section, answer tags present)."""
    problems = [f"fragment must not contain {tok}" for tok in _FORBIDDEN_IN_FRAGMENT if tok in fragment]
    first = next((ln for ln in fragment.splitlines() if ln.strip() and not ln.lstrip().startswith("%")), "")
    if not first.lstrip().startswith("\\section"):
        problems.append("fragment must start with \\section{...}")
    tags = _ANSWER_TAG_RE.findall(fragment)
    if len(tags) != len(_PROBLEM_RE.findall(fragment)):
        problems.append(
            f"every \\begin{{problem}} needs a '% answers: exN' tag above it "
            f"({len(tags)} tags, {len(_PROBLEM_RE.findall(fragment))} problems)"
        )
    if len(set(tags)) != len(tags):
        problems.append(f"duplicate answer tags: {tags}")
    return problems


def _sidecar_ids(path: Path) -> list[str]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return [str(ex.get("id")) for ex in data.get("exercises", [])]


def gate_variant(vdir: Path, title: str) -> VariantGate:
    """Shape + compile + house style + SymPy answers (tags must match the sidecar 1:1)."""
    fragment_path = vdir / FRAGMENT
    if not fragment_path.is_file():
        return VariantGate(vdir.name, False, [f"missing {FRAGMENT}"])
    fragment = fragment_path.read_text(encoding="utf-8")
    problems = check_fragment_shape(fragment)

    tags = _ANSWER_TAG_RE.findall(fragment)
    sidecar = vdir / SIDECAR
    if tags or sidecar.is_file():
        if not sidecar.is_file():
            problems.append(f"answer tags {tags} but no {SIDECAR}")
        else:
            try:
                report = verify_answers_file(sidecar)
                if not report.passed:
                    problems.append("answers: " + report.render().replace("\n", " | "))
                if sorted(_sidecar_ids(sidecar)) != sorted(tags):
                    problems.append(f"sidecar ids {_sidecar_ids(sidecar)} != answer tags {tags}")
            except (AnswersValidationError, json.JSONDecodeError) as exc:
                problems.append(f"answers sidecar invalid: {exc}")

    standalone = vdir / "standalone.tex"
    standalone.write_text(wrap_fragment(fragment, title), encoding="utf-8")
    qa = run_content_qa(standalone, compile_pdf=True)
    for check in qa.checks:
        if not check.passed:
            problems.extend(f"{check.name}: {p}" for p in check.problems or ["failed"])
    return VariantGate(vdir.name, not problems, problems)


def assign_letters(variants: list[str], rng: random.Random) -> dict[str, str]:
    """Shuffled letter -> variant map (hides generation order from the human)."""
    shuffled = variants[:]
    rng.shuffle(shuffled)
    return dict(zip(LETTERS, shuffled, strict=False))


def comparison_source(title: str, letters: dict[str, str], fragments: dict[str, str],
                      gates: dict[str, VariantGate]) -> str:
    """Cover page + one "Wariant X" band per variant, each on a fresh page."""
    items = "\n".join(
        f"  \\item \\textbf{{Wariant {letter}}}"
        + ("" if gates[v].ok else " --- \\emph{nie przeszedł bramek maszynowych}")
        for letter, v in letters.items()
    )
    parts = [
        "\\documentclass{matgraph}\n\\begin{document}\n",
        f"\\mgchapter{{Porównanie: {title}}}\n\n"
        "Wybierz najlepszy wariant i napisz w 1--2 zdaniach dlaczego "
        "(opcjonalnie: co warto wziąć z innego wariantu).\n\n"
        f"\\begin{{itemize}}\n{items}\n\\end{{itemize}}\n",
    ]
    for letter, v in letters.items():
        # Section numbers restart per variant: a running count would hint at the order.
        parts.append(
            f"\n\\clearpage\n\\mgchapter{{Wariant {letter}}}\n\\setcounter{{section}}{{0}}\n\n"
            f"{fragments[v].strip()}\n"
        )
    parts.append("\n\\end{document}\n")
    return "".join(parts)


def build_round(rdir: Path, title: str, *, rng: random.Random | None = None) -> dict[str, object]:
    """Gate every variant (sequentially), assemble + compile the comparison PDF, write the manifest."""
    rng = rng or random.Random()
    variants = sorted(p.name for p in rdir.iterdir() if p.is_dir() and (p / SEED_FILE).is_file())
    gates = {v: gate_variant(rdir / v, title) for v in variants}
    present = [v for v in variants if (rdir / v / FRAGMENT).is_file()]
    letters = assign_letters(present, rng)
    fragments = {v: (rdir / v / FRAGMENT).read_text(encoding="utf-8") for v in present}

    comparison = rdir / "comparison.tex"
    comparison.write_text(comparison_source(title, letters, fragments, gates), encoding="utf-8")
    qa = run_content_qa(comparison, compile_pdf=True, allow_undefined_refs=True)
    pdf = rdir / "comparison.pdf"
    if qa.pdf_path is not None and qa.pdf_path.is_file() and qa.pdf_path.resolve() != pdf.resolve():
        pdf.write_bytes(qa.pdf_path.read_bytes())

    manifest: dict[str, object] = {
        "title": title,
        "letters": letters,
        "gates": {v: asdict(g) for v, g in gates.items()},
        "comparison_pdf": str(pdf) if pdf.is_file() else None,
        "comparison_ok": qa.passed,
    }
    (rdir / MANIFEST).write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    return manifest
