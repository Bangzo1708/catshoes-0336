#!/usr/bin/env python3
"""Write one deterministic, judge-ready excuse for the cat-on-shoes bounty.

The entry is deliberately assembled from small narrative fragments instead of
being emitted as one opaque template string.  That structure keeps the joke's
beats explicit:

1. the speaker genuinely was on time;
2. the cat claimed the warm shoes;
3. the cat's stare turned the delay into a tiny power struggle; and
4. the meeting was lost to that very small authority figure.

Only the finished one-line excuse is written to the output file.
"""

from __future__ import annotations

import os
import sys
from dataclasses import dataclass
from pathlib import Path


MAX_EXCUSE_LENGTH = 159
DEFAULT_OUTPUT_NAME = "entry.txt"
GRADER_OUTPUT_PATH = Path("/output") / DEFAULT_OUTPUT_NAME


@dataclass(frozen=True)
class ExcuseParts:
    """The four beats that make the excuse specific rather than generic."""

    punctual_setup: str
    feline_claim: str
    landlord_stare: str
    meeting_punchline: str

    def ordered_fragments(self) -> tuple[str, str, str, str]:
        """Return the fragments in reading order, with punctuation attached."""

        return (
            self.punctual_setup,
            self.feline_claim,
            self.landlord_stare,
            self.meeting_punchline,
        )


def build_excuse() -> str:
    """Assemble the selected excuse from its narrative beats."""

    parts = ExcuseParts(
        punctual_setup="I was on time until",
        feline_claim="my cat claimed my warm shoes,",
        landlord_stare="stared without blinking like a tiny landlord,",
        meeting_punchline="and quietly vetoed my meeting.",
    )

    # Joining explicitly also normalises any accidental repeated spaces in a
    # future edit, while preserving the intended commas and final full stop.
    return " ".join(fragment.strip() for fragment in parts.ordered_fragments())


def validate_excuse(excuse: str) -> str:
    """Validate the competition constraints and return the clean excuse.

    The bounty asks for one funny line under 160 characters.  In addition to
    those hard rules, this checks that the central image has not been lost in
    an edit: the cat, the shoes, and the missed meeting all need to remain.
    """

    if not isinstance(excuse, str):
        raise TypeError("The excuse must be text.")

    cleaned = " ".join(excuse.split())

    if not cleaned:
        raise ValueError("The excuse must not be empty.")
    if "\n" in excuse or "\r" in excuse:
        raise ValueError("The excuse must occupy exactly one line.")
    if len(cleaned) > MAX_EXCUSE_LENGTH:
        raise ValueError(
            f"The excuse is {len(cleaned)} characters; "
            f"the limit is {MAX_EXCUSE_LENGTH}."
        )
    if cleaned != excuse:
        raise ValueError("The excuse contains irregular whitespace.")

    lowered = cleaned.casefold()
    required_images = ("cat", "shoes", "meeting")
    missing = [image for image in required_images if image not in lowered]
    if missing:
        raise ValueError(f"The excuse is missing required detail: {missing!r}")

    if not cleaned.endswith("."):
        raise ValueError("The excuse should end as a complete sentence.")

    return cleaned


def choose_output_path(arguments: list[str]) -> Path:
    """Choose where to write without ever creating or modifying ``/output``.

    An explicit path is useful for local verification.  In the grader, the
    existing ``/output`` directory is used as supplied.  Locally, when that
    directory is absent or not writable, the entry falls back to the current
    working directory.
    """

    if len(arguments) > 1:
        raise ValueError("Usage: python3 main.py [output-path]")
    if arguments:
        return Path(arguments[0]).expanduser()

    grader_directory = GRADER_OUTPUT_PATH.parent
    if grader_directory.is_dir() and os.access(grader_directory, os.W_OK):
        return GRADER_OUTPUT_PATH

    return Path.cwd() / DEFAULT_OUTPUT_NAME


def write_excuse(output_path: Path, excuse: str) -> None:
    """Write exactly one line, creating only a local parent if necessary."""

    # Never create, remove, or chmod the grader's /output directory itself.
    # For an explicitly requested local path, creating its parent is safe and
    # makes repeated verification runs convenient.
    if output_path.parent != Path("/output"):
        output_path.parent.mkdir(parents=True, exist_ok=True)

    output_path.write_text(f"{excuse}\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    """Build, validate, and write the entry; return a process exit code."""

    arguments = list(sys.argv[1:] if argv is None else argv)
    excuse = validate_excuse(build_excuse())
    output_path = choose_output_path(arguments)
    write_excuse(output_path, excuse)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
