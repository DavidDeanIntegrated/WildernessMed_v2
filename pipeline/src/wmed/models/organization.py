"""Issuing organizations, and which hostnames are authoritative for their work.

INVARIANT
    Whose site a hostname belongs to is KNOWLEDGE, not a string pattern.

Source admission can already tell an ISSUER_ORGANIZATION artifact from a
PUBLISHER one; what it could not do was establish which host belongs to which
issuing body, and it deliberately refused to guess from URL shape. This is the
knowledge it was missing, written down where a human can review it.

Nothing here ranks evidence. A body's guideline carries exactly the authority
the evidence policy gives it, whether the issuer or a publisher served the bytes.
"""

from __future__ import annotations

from datetime import date

from pydantic import BaseModel, Field


class IssuingOrganization(BaseModel):
    id: str = Field(pattern=r"^[a-z0-9][a-z0-9-]*$")
    canonical_name: str
    aliases: list[str] = Field(default_factory=list)
    official_domains: list[str] = Field(default_factory=list)
    #: Whether label-boundary subdomains of a configured domain count. A
    #: document host like `documents.example.org` usually should; an
    #: organization that publishes only from its apex can say so.
    allow_subdomains: bool = True
    #: Audit trail. A domain list nobody can review is a trust decision nobody
    #: made — these two fields are what make the registry auditable rather than
    #: magic.
    added: date | None = None
    basis: str = ""

    @property
    def all_names(self) -> list[str]:
        return [self.canonical_name, *self.aliases]
