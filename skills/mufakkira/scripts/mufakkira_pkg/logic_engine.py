"""Executable logic & consistency engine (Mantiq / Mihakk / Ikhtilaf detector).

Pure stdlib, zero eval():
1. Categorical syllogistic validation by exact Venn-region Boolean enumeration over
   all 2^8 region-occupancy models (modern non-existential default + explicit
   existential-import flag detection + quaternio-terminorum / 4-term rejection).
2. Propositional logic with a safe AST (list/dict JSON AST or safe infix string parser),
   Tseitin CNF transformation and DPLL SAT solver with unit propagation for:
     - entailment checking (returns counterexamples, catches affirming consequent)
     - premise consistency checking (ex falso quodlibet guard)
     - macro-ikhtilaf (Q 4:82) contradiction checks against settled O1 claims.
"""

from __future__ import annotations

import re
from itertools import product
from typing import Any

# ---------------------------------------------------------------------------
# 1. Categorical syllogistics
# Canonical roles: 'S' (minor/conclusion subject, bit 1), 'P' (major/conclusion predicate,
# bit 2), 'M' (middle term, bit 4). 8 possible regions r in 0..7 represent non-empty vs
# empty region occupancy (A/E/I/O properties depend only on emptiness/non-emptiness).
# ---------------------------------------------------------------------------

_ROLE_BIT = {"S": 1, "P": 2, "M": 4}


def _stmt_regions(mood: str, subj_role: str, pred_role: str) -> tuple[list[int], bool]:
    sb, pb = _ROLE_BIT[subj_role], _ROLE_BIT[pred_role]
    subj_not_pred = [r for r in range(8) if (r & sb) and not (r & pb)]
    subj_and_pred = [r for r in range(8) if (r & sb) and (r & pb)]
    if mood == "A":
        return subj_not_pred, True
    if mood == "E":
        return subj_and_pred, True
    if mood == "I":
        return subj_and_pred, False
    if mood == "O":
        return subj_not_pred, False
    raise ValueError(f"Invalid syllogism mood {mood!r}; expected A, E, I or O")


def _satisfied(mood: str, subj_role: str, pred_role: str, occupied: tuple[int, ...]) -> bool:
    regs, must_be_empty = _stmt_regions(mood, subj_role, pred_role)
    if must_be_empty:
        return all(r not in occupied for r in regs)
    return any(r in occupied for r in regs)


def check_syllogism(p1: list | tuple, p2: list | tuple, concl: list | tuple,
                    existential_import: bool = False) -> dict[str, Any]:
    """Validate categorical syllogism [mood, subject, predicate] statements.

    Barbara example: p1=['A','M','P'], p2=['A','S','M'], concl=['A','S','P'].
    """
    for idx, it in enumerate((p1, p2, concl)):
        if not isinstance(it, (list, tuple)) or len(it) != 3:
            return {"checked": False, "valid": False, "kind": "syllogistic",
                    "error": f"Syllogism statement {idx + 1} must be [mood, subject, predicate]"}
    moods = [str(x[0]).upper() for x in (p1, p2, concl)]
    if any(m not in ("A", "E", "I", "O") for m in moods):
        return {"checked": False, "valid": False, "kind": "syllogistic",
                "error": "Each statement mood must be one of A, E, I, O"}

    s_term, p_term = str(concl[1]).strip(), str(concl[2]).strip()
    p1_names = {str(p1[1]).strip(), str(p1[2]).strip()}
    p2_names = {str(p2[1]).strip(), str(p2[2]).strip()}
    all_terms = p1_names | p2_names | {s_term, p_term}
    if len(all_terms) != 3 or s_term == p_term:
        return {
            "checked": True, "valid": False, "kind": "syllogistic",
            "error": "quaternio_terminorum_or_missing_middle: exactly 3 distinct terms (S, P, one shared M) required",
            "distinct_terms": sorted(all_terms), "form": moods,
        }
    middle_candidates = p1_names & p2_names - {s_term, p_term}
    if len(middle_candidates) != 1:
        return {"checked": True, "valid": False, "kind": "syllogistic",
                "error": "middle_term_not_shared_cleanly_by_both_premises", "form": moods}
    m_term = next(iter(middle_candidates))

    t2r = {s_term: "S", p_term: "P", m_term: "M"}
    stmts = [(m, t2r[str(a).strip()], t2r[str(b).strip()])
             for (m, a, b) in ((moods[0], p1[1], p1[2]), (moods[1], p2[1], p2[2]), (moods[2], concl[1], concl[2]))]

    all_models = [tuple(i for i, f in enumerate(bits) if f) for bits in product((False, True), repeat=8)]
    prem_models = [occ for occ in all_models if _satisfied(*stmts[0], occ) and _satisfied(*stmts[1], occ)]
    prem_consistent = len(prem_models) > 0
    cex_modern = next((sorted(occ) for occ in prem_models if not _satisfied(*stmts[2], occ)), None)
    valid_modern = cex_modern is None

    ex_models = [occ for occ in prem_models if any(r & 1 for r in occ) and any(r & 2 for r in occ) and any(r & 4 for r in occ)]
    ex_cex = next((sorted(occ) for occ in ex_models if not _satisfied(*stmts[2], occ)), None)
    valid_ex = ex_cex is None and len(ex_models) > 0
    depends_ei = (not valid_modern) and valid_ex

    is_valid = valid_ex if existential_import else valid_modern
    cex = None if is_valid else (ex_cex if existential_import else cex_modern)
    return {
        "checked": True, "kind": "syllogistic", "valid": is_valid,
        "form": "".join(moods),
        "terms": {"S": s_term, "P": p_term, "M": m_term},
        "premises_consistent": prem_consistent,
        "explosion_warning": not prem_consistent,
        "valid_modern_boolean": valid_modern,
        "depends_on_existential_import": depends_ei,
        "existential_import_mode": existential_import,
        "counterexample_occupied_regions": cex,
        "counterexample_legend": "Each integer 0..7 is a binary S/P/M membership triple (bit0=S, bit1=P, bit2=M)",
    }


# ---------------------------------------------------------------------------
# 2. Safe propositional parser + Tseitin CNF + DPLL SAT
# AST: ("atom", name) | ("not", a) | ("and", *as) | ("or", *as) |
#      ("implies", a, b) | ("iff", a, b)
# ---------------------------------------------------------------------------

_TOKEN_RE = re.compile(r"\s*(<->|->|[()&|!~]|[A-Za-z0-9_':.\-]+)")


def _tokenize(s: str) -> list[str]:
    tokens, pos = [], 0
    while pos < len(s):
        if s[pos:].strip() == "":
            break
        m = _TOKEN_RE.match(s, pos)
        if not m:
            raise ValueError(f"Unrecognized token in formula at {pos}: {s[pos:pos + 20]!r}")
        tokens.append(m.group(1))
        pos = m.end()
    return tokens


def parse_formula(expr: Any) -> tuple:
    if isinstance(expr, str):
        s = expr.strip()
        if not s:
            raise ValueError("Empty formula string")
        if " " not in s and not any(ch in s for ch in ("(", ")", "&", "|", "!", "~", "->", "<->")):
            return ("atom", s)
        toks = _tokenize(s)
        node, idx = _parse_iff(toks, 0)
        if idx != len(toks):
            raise ValueError(f"Unexpected trailing tokens in formula: {toks[idx:]}")
        return node
    if isinstance(expr, (list, tuple)):
        if not expr:
            raise ValueError("Empty formula list")
        op = str(expr[0]).lower()
        if op == "not" and len(expr) == 2:
            return ("not", parse_formula(expr[1]))
        if op in ("and", "or") and len(expr) >= 3:
            return (op, *[parse_formula(e) for e in expr[1:]])
        if op in ("implies", "iff") and len(expr) == 3:
            return (op, parse_formula(expr[1]), parse_formula(expr[2]))
        raise ValueError(f"Unsupported formula operator/arity in {expr!r}")
    if isinstance(expr, dict):
        op = str(expr.get("op", "")).lower()
        return parse_formula([op] + list(expr.get("args", [])))
    raise ValueError(f"Cannot parse formula from {expr!r}")


def _parse_iff(toks, i):
    left, i = _parse_implies(toks, i)
    while i < len(toks) and toks[i] == "<->":
        right, i2 = _parse_implies(toks, i + 1)
        left, i = ("iff", left, right), i2
    return left, i


def _parse_implies(toks, i):
    left, i = _parse_or(toks, i)
    if i < len(toks) and toks[i] == "->":
        right, i2 = _parse_implies(toks, i + 1)
        return ("implies", left, right), i2
    return left, i


def _parse_or(toks, i):
    left, i = _parse_and(toks, i)
    while i < len(toks) and toks[i] == "|":
        right, i2 = _parse_and(toks, i + 1)
        left, i = ("or", left, right), i2
    return left, i


def _parse_and(toks, i):
    left, i = _parse_not(toks, i)
    while i < len(toks) and toks[i] == "&":
        right, i2 = _parse_not(toks, i + 1)
        left, i = ("and", left, right), i2
    return left, i


def _parse_not(toks, i):
    if i >= len(toks):
        raise ValueError("Unexpected end of formula")
    if toks[i] in ("!", "~"):
        sub, j = _parse_not(toks, i + 1)
        return ("not", sub), j
    if toks[i] == "(":
        sub, j = _parse_iff(toks, i + 1)
        if j >= len(toks) or toks[j] != ")":
            raise ValueError("Missing closing parenthesis in formula")
        return sub, j + 1
    tok = toks[i]
    if tok in ("&", "|", ")", "->", "<->"):
        raise ValueError(f"Unexpected operator {tok!r} in formula")
    return ("atom", tok), i + 1


class _CnfBuilder:
    def __init__(self) -> None:
        self.atom_to_id: dict[str, int] = {}
        self.next_id = 0

    def encode(self, node: tuple) -> tuple[int, list[list[int]]]:
        kind = node[0]
        if kind == "atom":
            if node[1] not in self.atom_to_id:
                self.next_id += 1
                self.atom_to_id[node[1]] = self.next_id
            return self.atom_to_id[node[1]], []
        if kind == "not":
            lit, cls = self.encode(node[1])
            return -lit, cls
        if kind in ("and", "or"):
            lits, out = [], []
            for sub in node[1:]:
                l, c = self.encode(sub)
                lits.append(l)
                out.extend(c)
            self.next_id += 1
            y = self.next_id
            if kind == "and":
                for l in lits:
                    out.append([-y, l])
                out.append([y] + [-l for l in lits])
            else:
                for l in lits:
                    out.append([y, -l])
                out.append([-y] + lits)
            return y, out
        if kind == "implies":
            a, ca = self.encode(node[1])
            b, cb = self.encode(node[2])
            self.next_id += 1
            y = self.next_id
            return y, ca + cb + [[-y, -a, b], [y, a], [y, -b]]
        if kind == "iff":
            a, ca = self.encode(node[1])
            b, cb = self.encode(node[2])
            self.next_id += 1
            y = self.next_id
            return y, ca + cb + [[-y, a, -b], [-y, -a, b], [y, -a, -b], [y, a, b]]
        raise ValueError(f"Unknown AST kind {kind}")

    def encode_set(self, nodes: list[tuple]) -> list[list[int]]:
        clauses: list[list[int]] = []
        for n in nodes:
            lit, cls = self.encode(n)
            clauses.extend(cls)
            clauses.append([lit])
        return clauses

    def readable_assignment(self, model: dict[int, bool]) -> dict[str, bool]:
        inv = {v: k for k, v in self.atom_to_id.items()}
        return {inv[var]: bool(val) for var, val in model.items() if var in inv}


def _simplify(clauses: list[list[int]], assign: dict[int, bool]) -> list[list[int]] | None:
    out = []
    for c in clauses:
        new_c, sat = [], False
        for lit in c:
            var = abs(lit)
            if var in assign:
                val = assign[var]
                if (lit > 0 and val) or (lit < 0 and not val):
                    sat = True
                    break
            else:
                new_c.append(lit)
        if sat:
            continue
        if not new_c:
            return None
        out.append(new_c)
    return out


def dpll(clauses: list[list[int]], assign: dict[int, bool] | None = None) -> dict[int, bool] | None:
    """Complete DPLL SAT solver with unit propagation and pure-literal elimination."""
    assign = dict(assign or {})
    while True:
        clauses = _simplify(clauses, assign)
        if clauses is None:
            return None
        if not clauses:
            return assign
        unit = next((c[0] for c in clauses if len(c) == 1), None)
        if unit is not None:
            var, val = abs(unit), unit > 0
            if var in assign and assign[var] != val:
                return None
            assign[var] = val
            continue
        signs: dict[int, set[int]] = {}
        for c in clauses:
            for lit in c:
                signs.setdefault(abs(lit), set()).add(1 if lit > 0 else -1)
        pure = next(((v, next(iter(s)) == 1) for v, s in signs.items() if v not in assign and len(s) == 1), None)
        if pure is not None:
            assign[pure[0]] = pure[1]
            continue
        break
    shortest = min(clauses, key=len)
    var = abs(shortest[0])
    for val in (True, False):
        a2 = dict(assign)
        a2[var] = val
        res = dpll(clauses, a2)
        if res is not None:
            return res
    return None


def check_propositional(premises: list[Any], conclusion: Any) -> dict[str, Any]:
    """Check propositional entailment and premise consistency via DPLL."""
    try:
        p_asts = [parse_formula(p) for p in premises]
        c_ast = parse_formula(conclusion)
    except Exception as e:
        return {"checked": False, "valid": False, "kind": "propositional", "error": str(e)}

    b1 = _CnfBuilder()
    p_cls = b1.encode_set(p_asts)
    if dpll(p_cls) is None:
        return {
            "checked": True, "kind": "propositional", "valid": False,
            "premises_consistent": False, "explosion_warning": True,
            "error": "Premises mutually contradictory (ex falso quodlibet — cannot ground sound Qati knowledge)",
        }

    # Shared atom mapping for premises + NOT conclusion
    b2 = _CnfBuilder()
    all_cls = b2.encode_set(p_asts)
    nl, nc = b2.encode(("not", c_ast))
    all_cls.extend(nc)
    all_cls.append([nl])
    model_cex = dpll(all_cls)
    valid = model_cex is None
    return {
        "checked": True, "kind": "propositional", "valid": valid,
        "premises_consistent": True, "explosion_warning": False,
        "counterexample": None if valid else b2.readable_assignment(model_cex),
        "atoms": sorted(b2.atom_to_id.keys()),
    }


def check_formal(premises_formal: list[Any] | None, conclusion_formal: Any | None,
                 syllogism: dict | list | None = None,
                 known_formal_claims: list[Any] | None = None) -> dict[str, Any]:
    """Unified formal gate for Track A (R3/R4) and R5 macro-consistency."""
    if syllogism:
        if isinstance(syllogism, dict):
            p1 = syllogism.get("p1")
            p2 = syllogism.get("p2")
            c = syllogism.get("conclusion", syllogism.get("c"))
            ei = bool(syllogism.get("existential_import", False))
        else:
            p1, p2, c = syllogism[0], syllogism[1], syllogism[2]
            ei = False
        sy = check_syllogism(p1, p2, c, ei)
        sy["ikhtilaf_with_known"] = None  # categorical terms need predicate mapping to join with O1 CNF
        return sy

    if conclusion_formal is not None and premises_formal is not None:
        pr = check_propositional(premises_formal, conclusion_formal)
        if known_formal_claims and pr.get("premises_consistent"):
            try:
                b3 = _CnfBuilder()
                nodes = [parse_formula(x) for x in (list(premises_formal) + list(known_formal_claims) + [conclusion_formal])]
                cls = b3.encode_set(nodes)
                pr["ikhtilaf_with_known"] = dpll(cls) is None
            except Exception as e:
                pr["ikhtilaf_with_known"] = None
                pr["ikhtilaf_check_error"] = str(e)
        else:
            pr["ikhtilaf_with_known"] = False if not known_formal_claims else None
        return pr

    return {
        "checked": False, "valid": None, "premises_consistent": None,
        "ikhtilaf_with_known": None,
        "note": "No formal syllogism/propositional spec supplied — natural-language premises recorded for model rubric check; Qati ceiling capped at Zann (conservative rule).",
    }
