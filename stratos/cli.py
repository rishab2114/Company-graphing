"""Command line: python -m stratos <command> ..."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date

from . import benchmark as bm
from .baselines import similarity_ranking
from .discovery import MAX_DEPTH, SearchLimitError, discover, served_industries, threats
from .graph import GraphError, KnowledgeGraph
from .spillover import propagate
from . import certificate as cert
from . import evidence as ev
from . import exp1

DISCLAIMER = (
    "Scores rank hypotheses by how well the graph supports them. They use "
    "placeholder weights, are not probabilities of commercial success and "
    "have not been calibrated."
)


def _load(args, *ids: str) -> KnowledgeGraph:
    """Load the graph as of --as-of (default: today, so expired links drop
    out) and check that the named ids exist."""
    g = KnowledgeGraph.load(args.graph)
    when = date.fromisoformat(args.as_of) if args.as_of else date.today()
    cut = g.as_of(when)
    for i in ids:
        if i and i not in cut.nodes:
            where = "in the graph" if i not in g.nodes else f"as of {when} (asserted later)"
            raise SystemExit(f"stratos: node '{i}' is not known {where}")
    if cut.dropped_undated and args.as_of:
        print(f"note: {cut.dropped_undated} undated hypothesis edge(s) left out of the "
              f"{when} cut", file=sys.stderr)
    return cut


def _depth(value: str) -> int:
    n = int(value)
    if not 1 <= n <= MAX_DEPTH:
        raise argparse.ArgumentTypeError(f"depth must be between 1 and {MAX_DEPTH}")
    return n


def _positive(value: str) -> int:
    n = int(value)
    if n < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return n


def _cmd_validate(args) -> int:
    g = KnowledgeGraph.load(args.graph)  # raises on any rule violation
    print(json.dumps(g.stats(), indent=2))
    return 0


def _cmd_discover(args) -> int:
    g = _load(args, args.company)
    opps = discover(g, args.company, max_depth=args.depth)[: args.top]
    threatening = {t.source for t in threats(g, args.company)}
    if args.json:
        print(json.dumps([
            {
                "industry": o.target,
                "name": o.name,
                "kind": o.kind,
                "score": round(o.score, 4),
                "actionable": o.actionable,
                "best_path": o.paths[0].describe(g),
                "paths": len(o.paths),
                "evidence_gaps": [e.key for e in o.evidence_gaps],
                "enablers": [e.key for e in o.enablers],
                "also_threat": o.target in threatening,
            }
            for o in opps
        ], indent=2))
        return 0
    print(f"Opportunities for {g.nodes[args.company].name}\n{DISCLAIMER}\n")
    for i, o in enumerate(opps, 1):
        status = "evidence-backed" if o.actionable else f"{len(o.evidence_gaps)} unverified link(s)"
        warn = "  ALSO A THREAT" if o.target in threatening else ""
        print(f"{i:>2}. [{o.kind}] {o.name}  score={o.score:.3f}  paths={len(o.paths)}  ({status}){warn}")
        print(f"      {o.paths[0].describe(g)}")
        for e in o.enablers:
            print(f"      enabler: {e.key}  [{e.verification.value}]")
    sim = similarity_ranking(g, args.company)[: args.top]
    print("\nBaseline (plain text similarity), for comparison:")
    for i, (c, s) in enumerate(sim, 1):
        print(f"{i:>2}. {g.nodes[c].name}  sim={s:.3f}")
    return 0


def _cmd_threats(args) -> int:
    g = _load(args, args.company)
    for t in threats(g, args.company):
        print(f"- {t.name} could substitute for {g.nodes[t.threatened].name} "
              f"[{t.edge.verification.value}] {t.edge.note}")
    return 0


def _cmd_spillover(args) -> int:
    g = _load(args, args.event, args.company)
    relevant: set[str] = set()
    if args.company:
        relevant = {o.target for o in discover(g, args.company)} | served_industries(g, args.company)
    print(f"Spillover from: {g.nodes[args.event].name}")
    print("Directions and orders of effect are hypotheses; magnitudes use uncalibrated defaults.")
    print("Only the strongest path per node is shown: opposing effects may be hidden.\n")
    for eff in propagate(g, args.event, max_order=args.order):
        mark = "  <- relevant to company" if eff.node in relevant else ""
        print(f"order {eff.order}  {eff.direction:<4} {eff.impact:+.3f}  {eff.name}{mark}")
    return 0


def _cmd_benchmark(args) -> int:
    g = KnowledgeGraph.load(args.graph)
    cases = bm.load_cases(args.cases)
    external = [bm.load_ranking(p) for p in args.external]
    scores = bm.evaluate(cases, g, bm.DEFAULT_RANKERS, external, k=args.k)
    print(json.dumps([s.as_dict() for s in scores], indent=2))
    return 0


def _cmd_exp1_validate(args) -> int:
    cases = exp1.load_cases(args.cases)
    print(f"{len(cases)} case(s) valid")
    return 0


def _cmd_exp1_coverage(args) -> int:
    cov = exp1.coverage(exp1.load_cases(args.cases), args.min_per_cell)
    print(json.dumps(cov, indent=2))
    return 0


def _cmd_exp1_seal(args) -> int:
    print(f"{exp1.seal_key(args.key)}  {args.key}")
    return 0


def _cmd_exp1_verify(args) -> int:
    with open(args.sha_file, encoding="utf-8") as fh:
        expected = fh.read()
    if not exp1.verify_key(args.key, expected):
        raise SystemExit("stratos: key does not match the sealed hash")
    print("key matches the sealed hash")
    return 0


def _cmd_exp1_score(args) -> int:
    with open(args.scores, encoding="utf-8") as fh:
        data = json.load(fh)
    sha = None
    if args.key_sha:
        with open(args.key_sha, encoding="utf-8") as fh:
            sha = fh.read().strip().split()[0]
    result = exp1.score(data, sha)
    cov = exp1.coverage(exp1.load_cases(args.cases)) if args.cases else None
    if args.report:
        with open(args.report, "w", encoding="utf-8") as fh:
            fh.write(exp1.report_markdown(result, cov))
        print(f"wrote {args.report}: decision {result['decision']['result']}")
    else:
        print(json.dumps(result, indent=2))
    return 0


def _cmd_exp1_certify(args) -> int:
    ledger = cert.load_ledger(args.ledger)
    checks, atoms = [], []
    if args.atoms:
        bundle = ev.load_public_json(args.atoms)
        atoms = bundle.get("atoms", [])
        question = bundle.get("question", {"context": {}})
        checks = [ev.verify_evidence_compatibility(a, question) for a in atoms]
    print(json.dumps(cert.certify(ledger, checks, atoms), indent=2))
    return 0


def _cmd_exp1_gate(args) -> int:
    bundle = ev.load_public_json(args.atoms)
    question = bundle.get("question", {"context": {}})
    out = [ev.verify_evidence_compatibility(a, question) for a in bundle.get("atoms", [])]
    print(json.dumps(out, indent=2))
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="stratos", description="STRATOS opportunity discovery prototype")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("validate", help="load a graph and check every edge rule")
    s.add_argument("graph")
    s.set_defaults(func=_cmd_validate)

    s = sub.add_parser("discover", help="rank cross-industry opportunities for a company")
    s.add_argument("graph")
    s.add_argument("company")
    s.add_argument("--depth", type=_depth, default=4)
    s.add_argument("--top", type=_positive, default=15)
    s.add_argument("--as-of", help="cut the graph at this date (YYYY-MM-DD; default today)")
    s.add_argument("--json", action="store_true")
    s.set_defaults(func=_cmd_discover)

    s = sub.add_parser("threats", help="substitutes that threaten the company")
    s.add_argument("graph")
    s.add_argument("company")
    s.add_argument("--as-of", help="cut the graph at this date (YYYY-MM-DD; default today)")
    s.set_defaults(func=_cmd_threats)

    s = sub.add_parser("spillover", help="trace trickle-down effects of an event")
    s.add_argument("graph")
    s.add_argument("event")
    s.add_argument("--company")
    s.add_argument("--order", type=_positive, default=3)
    s.add_argument("--as-of", help="cut the graph at this date (YYYY-MM-DD; default today)")
    s.set_defaults(func=_cmd_spillover)

    s = sub.add_parser("benchmark", help="historical benchmark against baselines")
    s.add_argument("graph")
    s.add_argument("cases")
    s.add_argument("--external", nargs="*", default=[], help="ranking files from LLM baselines")
    s.add_argument("-k", type=_positive, default=3)
    s.set_defaults(func=_cmd_benchmark)

    e = sub.add_parser("exp1", help="Experiment 1: blinded error-catching benchmark")
    esub = e.add_subparsers(dest="exp1_cmd", required=True)
    s = esub.add_parser("validate", help="check every case file in a folder")
    s.add_argument("cases")
    s.set_defaults(func=_cmd_exp1_validate)
    s = esub.add_parser("coverage", help="counts by sector, template, market, and gaps to fill")
    s.add_argument("cases")
    s.add_argument("--min-per-cell", type=_positive, default=1)
    s.set_defaults(func=_cmd_exp1_coverage)
    s = esub.add_parser("seal-key", help="print the SHA-256 of a key file (commit only the hash)")
    s.add_argument("key")
    s.set_defaults(func=_cmd_exp1_seal)
    s = esub.add_parser("verify-key", help="check a key file against the committed hash")
    s.add_argument("key")
    s.add_argument("sha_file")
    s.set_defaults(func=_cmd_exp1_verify)
    s = esub.add_parser("score", help="score reviewer labels and apply the decision rule")
    s.add_argument("scores")
    s.add_argument("--key-sha", help="file holding the sealed key hash; must match scores.key_sha256")
    s.add_argument("--cases", help="case folder, to add dataset coverage to the report")
    s.add_argument("--report", help="write a Markdown report here")
    s.set_defaults(func=_cmd_exp1_score)
    s = esub.add_parser("certify", help="economic certificate from a ledger (two code paths)")
    s.add_argument("ledger")
    s.add_argument("--atoms", help="JSON with 'question' and 'atoms' to gate the inputs")
    s.set_defaults(func=_cmd_exp1_certify)
    s = esub.add_parser("gate", help="context-key compatibility check for evidence atoms")
    s.add_argument("atoms")
    s.set_defaults(func=_cmd_exp1_gate)

    args = p.parse_args(argv)
    try:
        return args.func(args)
    except (GraphError, SearchLimitError, ValueError, OSError) as exc:
        raise SystemExit(f"stratos: {exc}")


if __name__ == "__main__":
    sys.exit(main())
