"""input — parse and validate the input curriculum series (Tier 1 pipeline entry point).

The series JSON is the pipeline's input (see docs/requirements.md §2). This package validates
it (syntax + schema) and exposes a typed model for downstream stages. Malformed input must fail
fast here, never propagate silently.
"""

from mathpdf.input.model import Series, Subtemat, Temat, Zadanie
from mathpdf.input.validate import SeriesValidationError, load_series, validate_series

__all__ = [
    "Series",
    "Temat",
    "Subtemat",
    "Zadanie",
    "SeriesValidationError",
    "load_series",
    "validate_series",
]
