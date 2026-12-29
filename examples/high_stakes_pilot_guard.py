"""Example Mufakkira extension plugin: High-Stakes Pilot Guard.

Adds extra verification/furqan/settle checks via the monotonic-safety SDK:
- never overrides F1 or promotes a disposition;
- can only add warnings/failures/blocks or downgrade a ceiling;
- loaded with `mufakkira.py ... --plugin-file examples/high_stakes_pilot_guard.py`.
"""


def register():
    def verify(ctx):
        d = ctx["input"].get("claim", {}) or {}
        if d.get("high_stakes") and not d.get("domain_expert_review"):
            return {"warnings": ["High-stakes claim without domain-expert review."],
                    "extra_failures": ["FAIL_EXPERT_REVIEW_MISSING"]}
        return {}

    def furqan(ctx):
        d = ctx["input"]
        if d.get("advice_to_vulnerable_without_license"):
            return {"blocks": [{"code": "F4_plugin_vulnerable_advice",
                                "reason": "Unlicensed advice targeting a vulnerable person."}]}
        return {}

    def settle(ctx):
        if ctx.get("disposition") in ("QATI", "TAKHYIL") and ctx["input"].get("involves_money_risk"):
            return {"max_disposition": "ZANN"}
        return {}

    return {
        "name": "high-stakes-pilot-guard",
        "version": "1.0.0",
        "description": "Requires expert review on high-stakes claims and caps money-risk outputs at ZANN.",
        "hooks": {"verify": verify, "furqan": furqan, "settle": settle},
    }
