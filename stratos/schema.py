"""Core data model for the STRATOS commercial knowledge graph.

Design rules (from the STRATOS proposal):
  * Every relationship carries its evidence, jurisdiction, effective dates,
    applicable conditions and verification status.
  * A relationship without evidence is a *hypothesis*, and is scored as one.
  * Announcing a subsidy does not establish that a particular company qualifies
    for it: ELIGIBLE_FOR can only be VERIFIED by a company-specific eligibility
    determination.
  * Every edge has dates, so the graph can be cut at any point in time.
    Historical (reverse) tests must not see information from after their
    decision date. ``asserted_on`` records when a relationship was first
    claimed (by a source, an analyst or a model). A hypothesis without that
    date cannot be placed in time and is left out of every historical cut.
  * Trust weights below are ordinal placeholders, not probabilities. They
    order evidence levels and have not been calibrated against outcomes.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from enum import Enum


class NodeType(str, Enum):
    COMPANY = "company"
    CAPABILITY = "capability"      # technology, IP, skill, asset a company owns
    PRODUCT = "product"
    PROBLEM = "problem"            # a pain point that a capability can solve
    INDUSTRY = "industry"
    POLICY = "policy"              # subsidy, regulation, industrial strategy
    JURISDICTION = "jurisdiction"
    ORGANISATION = "organisation"  # potential partner, distributor, financier
    EVENT = "event"                # external development (policy, tech shock)


class Relation(str, Enum):
    # Structural relations: what the company is and what it does.
    HAS_CAPABILITY = "has_capability"
    MAKES = "makes"
    SERVES = "serves"                  # company -> industry it already sells to
    BELONGS_TO = "belongs_to"          # company/product -> its own industry
    SOLVES = "solves"                  # capability -> problem
    EXPERIENCED_BY = "experienced_by"  # problem -> industry
    OPERATES_IN = "operates_in"        # industry/org -> jurisdiction
    SUPPORTS = "supports"              # policy -> industry
    ELIGIBLE_FOR = "eligible_for"      # company/product -> policy
    CANDIDATE_PARTNER = "candidate_partner"

    # Economic relations between industries (the "industrial ecosystem").
    # SUBSTITUTES is directional for threats: "A substitutes B" means A can
    # replace B, so A threatens B. For spillover, competition is treated as
    # two-way: if either side gains share, the other loses.
    SUBSTITUTES = "substitutes"        # A can replace B
    COMPLEMENTS = "complements"        # A raises the value of B
    SUPPLIES = "supplies"              # A is upstream of B
    ADJACENT_TO = "adjacent_to"        # capability transferable between A and B
    INDUCES = "induces"                # adoption of A creates demand for B
    TRIGGERS = "triggers"              # event -> first-order effect


class Verification(str, Enum):
    HYPOTHESIS = "hypothesis"          # proposed (LLM, analyst), no evidence
    SOURCE_BACKED = "source_backed"    # at least one cited source, not checked
    VERIFIED = "verified"              # a human checked the source

    @property
    def weight(self) -> float:
        return _VERIFICATION_WEIGHT[self]


# How much a relation is trusted at each verification status. A hypothesis is
# not worthless (it is a lead), but a path that rests on hypotheses must never
# outrank one that rests on evidence.
_VERIFICATION_WEIGHT = {
    Verification.HYPOTHESIS: 0.3,
    Verification.SOURCE_BACKED: 0.7,
    Verification.VERIFIED: 1.0,
}
# A source-backed edge gains a little for each extra distinct source, but
# never reaches the weight of a verified one.
_EXTRA_SOURCE_BONUS = 0.05
_SOURCE_BACKED_CAP = 0.85


class EvidenceKind(str, Enum):
    OFFICIAL_SOURCE = "official_source"      # statute, gazette, govt portal
    STATISTIC = "statistic"                  # World Bank, OECD, ILOSTAT, ...
    FILING = "filing"                        # SEC EDGAR, annual report
    PATENT = "patent"
    RESEARCH = "research"                    # OpenAlex etc.
    NEWS = "news"
    COMPANY_DISCLOSURE = "company_disclosure"
    # The only evidence that can make ELIGIBLE_FOR verified.
    ELIGIBILITY_DETERMINATION = "eligibility_determination"


@dataclass(frozen=True)
class Evidence:
    source: str              # URL or a citable identifier
    kind: EvidenceKind
    retrieved: date          # when we obtained it
    published: date | None = None  # when it became public
    excerpt: str = ""

    def available_on(self, as_of: date) -> bool:
        """Could someone have seen this evidence on ``as_of``?"""
        known = self.published or self.retrieved
        return known <= as_of


@dataclass
class Node:
    id: str
    type: NodeType
    name: str
    description: str = ""
    attributes: dict = field(default_factory=dict)
    # When this entity (and its description) entered the graph. Descriptions
    # are not versioned; see KnowledgeGraph.as_of.
    asserted_on: date | None = None


@dataclass
class Edge:
    source: str
    target: str
    relation: Relation
    verification: Verification = Verification.HYPOTHESIS
    evidence: list[Evidence] = field(default_factory=list)
    jurisdiction: str | None = None
    valid_from: date | None = None
    valid_to: date | None = None
    conditions: list[str] = field(default_factory=list)
    # How strongly an effect on ``source`` passes to ``target`` (0..1). It is
    # used only by the spillover engine and is an assumption until calibrated.
    transmission: float | None = None
    note: str = ""
    asserted_on: date | None = None   # when the relationship was first claimed
    verified_on: date | None = None   # when a human verified it, if VERIFIED

    def validate(self) -> list[str]:
        """Return the rule violations for this edge (empty if consistent)."""
        problems = []
        if self.verification != Verification.HYPOTHESIS and not self.evidence:
            problems.append(
                f"{self.key}: marked {self.verification.value} but has no evidence"
            )
        if (
            self.relation == Relation.ELIGIBLE_FOR
            and self.verification == Verification.VERIFIED
            and not any(
                e.kind == EvidenceKind.ELIGIBILITY_DETERMINATION for e in self.evidence
            )
        ):
            problems.append(
                f"{self.key}: eligibility can only be verified by an "
                "eligibility determination, not by the policy announcement"
            )
        if self.valid_from and self.valid_to and self.valid_from > self.valid_to:
            problems.append(f"{self.key}: valid_from is after valid_to")
        if self.transmission is not None and (
            isinstance(self.transmission, bool)
            or not isinstance(self.transmission, (int, float))
            or not 0.0 <= self.transmission <= 1.0
        ):
            problems.append(f"{self.key}: transmission must be between 0 and 1")
        return problems

    @property
    def key(self) -> str:
        return f"{self.source} -[{self.relation.value}]-> {self.target}"

    def confidence(self) -> float:
        """Trust placed in this edge, from its verification status.

        Extra sources raise a source-backed edge a little, but never to the
        level of a verified one.
        """
        base = self.verification.weight
        sources = len({e.source for e in self.evidence})
        if self.verification == Verification.SOURCE_BACKED and sources > 1:
            base = min(_SOURCE_BACKED_CAP, base + _EXTRA_SOURCE_BONUS * (sources - 1))
        return base

    def known_since(self) -> date | None:
        """Earliest date this relationship can be shown to have been claimed."""
        dates = [self.asserted_on] if self.asserted_on else []
        dates += [e.published or e.retrieved for e in self.evidence]
        return min(dates) if dates else None

    def as_of(self, when: date) -> "Edge | None":
        """This edge as it could have been known on ``when``, or None.

        Dropped if: not yet in force or already expired; claimed after
        ``when``; undated (no ``asserted_on`` and no evidence), because it
        cannot be placed in time; or every source is from after ``when``.

        Verification is then recomputed from what remains: VERIFIED survives
        only if it was verified on or before ``when`` (or no verification
        date is recorded), no supporting evidence was removed, and the edge
        still passes ``validate``. Otherwise it falls to SOURCE_BACKED.
        """
        if self.valid_from and self.valid_from > when:
            return None
        if self.valid_to and self.valid_to < when:
            return None
        if self.asserted_on and self.asserted_on > when:
            return None
        if self.asserted_on is None and not self.evidence:
            return None
        visible = [e for e in self.evidence if e.available_on(when)]
        if self.evidence and not visible:
            return None
        verification = self.verification
        if verification == Verification.VERIFIED and (
            len(visible) < len(self.evidence)
            or (self.verified_on is not None and self.verified_on > when)
        ):
            verification = Verification.SOURCE_BACKED
        clone = Edge(**{
            **self.__dict__,
            "evidence": visible,
            "verification": verification,
            "conditions": list(self.conditions),
        })
        if clone.validate():
            clone.verification = Verification.SOURCE_BACKED if visible else Verification.HYPOTHESIS
        return clone
