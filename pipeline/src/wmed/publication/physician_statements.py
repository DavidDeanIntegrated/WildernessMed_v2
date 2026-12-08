"""Physician-endorsed chapter statements (2026-10-03).

The body→packet coverage audit (`wmed.publication.recommendation_coverage`)
refuses an active recommendation that no packet claim states. That is right for
everything an author or a model writes. It leaves no route for the one kind of
guidance a source cannot supply: a physician's own clinical judgement, given for
a specific chapter, where the sources are silent (trauma-head D2/D3: backcountry
evacuation for red flags; remote clinician contact within 24 hours).

This module is that route, kept deliberately narrow:

* The statement is recorded by a human in `curriculum/physician-statements.yaml`,
  verbatim, with who decided it, when, and where the decision is recorded.
* Its text must open with `LABEL`, so a reader always sees that the sentence is
  physician judgement and not source guidance.
* A body sentence earns the `physician_judgement` coverage status only when it
  is that exact text for that topic (whitespace-normalized). A paraphrase, a
  different topic, or a labelled sentence with no recorded statement is audited
  as before, and is still refused when unbound.

It binds nothing else and approves nothing: the verifier still reads the
sentence and may raise a finding, which closes only by the physician's
pair-bound adjudication. It does not touch the publication gate.
"""

from __future__ import annotations

from collections.abc import Iterable
from datetime import date
from pathlib import Path

import yaml
from pydantic import BaseModel, Field, field_validator

#: Every physician statement opens with this text, so the attribution is
#: visible in the chapter itself.
LABEL = "Physician judgement for this chapter, not stated by the sources:"

SCHEMA_VERSION = 1


def normalize(text: str) -> str:
    return " ".join(text.split())


class PhysicianStatement(BaseModel):
    id: str
    topic_id: str
    text: str
    decided_by: str
    decided_on: date
    #: Where the decision is recorded verbatim (a run record or a document).
    record: str
    note: str = ""

    @field_validator("text")
    @classmethod
    def _labelled(cls, value: str) -> str:
        if not normalize(value).startswith(LABEL):
            raise ValueError(f"a physician statement must open with {LABEL!r}")
        if normalize(value) == LABEL:
            raise ValueError("a physician statement must say something after the label")
        return value

    @field_validator("id", "topic_id", "decided_by", "record")
    @classmethod
    def _required(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("must not be empty")
        return value


class PhysicianStatements(BaseModel):
    schema_version: int = SCHEMA_VERSION
    statements: list[PhysicianStatement] = Field(default_factory=list)

    @field_validator("statements")
    @classmethod
    def _unique_ids(cls, value: list[PhysicianStatement]) -> list[PhysicianStatement]:
        seen: set[str] = set()
        for s in value:
            if s.id in seen:
                raise ValueError(f"duplicate physician statement id {s.id!r}")
            seen.add(s.id)
        return value

    def texts_for(self, topic_id: str) -> list[str]:
        return [s.text for s in self.statements if s.topic_id == topic_id]


def load(path: Path) -> PhysicianStatements:
    """The recorded statements. A missing file means none were recorded; a
    malformed one fails loudly rather than silently admitting nothing (or
    everything)."""
    if not path.is_file():
        return PhysicianStatements()
    data = yaml.safe_load(path.read_text()) or {}
    return PhysicianStatements.model_validate(data)


def statements_for(paths, topic_id: str) -> list[str]:
    """Statement texts recorded for one topic, from the behaviour root's curriculum."""
    return load(paths.physician_statements_file).texts_for(topic_id)


def matches(sentence: str, statements: Iterable[str]) -> bool:
    """Is this body sentence exactly one of the recorded statements?"""
    norm = normalize(sentence)
    if not norm.startswith(LABEL):
        return False
    return any(norm == normalize(s) for s in statements)
