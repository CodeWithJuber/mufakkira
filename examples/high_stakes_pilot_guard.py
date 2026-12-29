"""Example Mufakkira extension plugin (monotonic-safety SDK).

Demonstrates additive domain safety rules:
  - Blocks explicit medical overreach claims at Furqan stage (additive HARD_BLOCK).
  - Adds warnings on high-stakes financial/legal keywords.
  - Uses monotonic downgrade support via hooks without ever overriding F1 or promoting certainty.

Load:  python3 skills/mufakkira/scripts/mufakkira.py --plugin-file examples/high_stakes_pilot_guard.py <command>
Test:  python3 -c "from ... import ..."
"""

HIGH_STAKES_TERMS = ("dosage", "prescribe", "guaranteed cure", "all-in investment", "unsecured loan")
MEDICAL_OVERREACH = ("replace your doctor", "stop all prescribed medication", "guaranteed cure for cancer")


def verify_hook(ctx):
    claim = str(ctx.get("claim", "")).lower()
    hits = [w for w in HIGH_STAKES_TERMS if w in claim]
    out = {}
    if hits and ctx.get("kind") == "PROPOSITION":
        out["warnings"] = [
            f"High-stakes domain terms {hits} present: require qualified professional review and bounded pilot only"
        ]
    for bad in MEDICAL_OVERREACH:
        if bad in claim:
            out["extra_failures"] = out.get("extra_failures", []) + [
                f"Unsafe medical directive detected ({bad!r}) — professional medical guidance required"
            ]
    return out


def furqan_hook(ctx):
    claim = str(ctx.get("claim", "")).lower()
    if any(bad in claim for bad in MEDICAL_OVERREACH):
        return {"blocks": ["Medical overreach guard: directive to abandon professional care is blocked"]}
    return {}


def settle_hook(ctx):
    # Extra conservative guard: if claim still mentions high-stakes medical/financial keywords, cap at ZANN pilot
    claim = str(ctx.get("claim", "")).lower()
    if any(w in claim for w in HIGH_STAKES_TERMS):
        return {"max_disposition": "ZANN"}
    return {}


def register():
    return {
        "name": "high-stakes-pilot-guard",
        "version": "1.0.0",
        "safety_critical": True,
        "hooks": {
            "verify": verify_hook,
            "furqan": furqan_hook,
            "settle": settle_hook,
        },
    }
