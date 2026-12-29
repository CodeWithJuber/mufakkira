"""Mufakkira Microkernel Plugin SDK — extensible hooks with monotonic-safety guarantees.

External plugins add capabilities WITHOUT being able to weaken built-in Qur'anic/epistemic
guardrails:
  - Hooks: intake, verify, furqan, settle, report
  - Allowed contributions: extra warnings, extra tags, extra checks, ADDITIONAL failures/blocks,
    certainty DOWNGRADES (e.g. cap QATI at ZANN or restrict to TAWAQQUF/MARDUD).
  - Forbidden and actively neutralized: overriding a built-in FAIL/HARD_BLOCK with PASS,
    upgrading disposition certainty (ZANN -> QATI), or rewriting verified `quran_arabic`.
  - Fail-closed on safety hooks: if a third-party hook raises an unhandled exception during
    verify/furqan/settle, the run fails closed (cannot silently externalize with a broken
    safety plugin). Plugin exceptions on intake are caught and recorded as warnings.
  - Loading is explicit-local-only: a specific .py file path or manifest entry supplied by
    the caller. Never scans network or auto-imports arbitrary code.
"""

from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import os
from typing import Any, Callable

VALID_HOOKS = ("intake", "verify", "furqan", "settle", "report")


class _PluginErrorGuard(Exception):
    pass


class PluginRegistry:
    def __init__(self) -> None:
        self.plugins: list[dict[str, Any]] = []
        self.disabled: set[str] = set()

    def register_dict(self, spec: dict[str, Any], origin: str = "in-process") -> None:
        name = str(spec.get("name", "")).strip()
        if not name:
            raise ValueError("Plugin spec requires a non-empty 'name'")
        hooks = spec.get("hooks", {})
        for hk in hooks:
            if hk not in VALID_HOOKS:
                raise ValueError(f"Plugin {name!r} registers unknown hook {hk!r}; valid hooks: {VALID_HOOKS}")
            if not callable(hooks[hk]):
                raise ValueError(f"Plugin {name!r} hook {hk!r} is not callable")
        self.plugins.append({
            "name": name, "version": str(spec.get("version", "0.1.0")),
            "hooks": hooks, "origin": origin, "safety_critical": bool(spec.get("safety_critical", True)),
        })

    def load_file(self, path: str) -> None:
        rp = os.path.realpath(os.path.abspath(path))
        if not rp.endswith(".py") or not os.path.isfile(rp):
            raise ValueError(f"Plugin file must be an existing local .py file: {path}")
        mod_name = f"mufakkira_ext_{hashlib.md5(rp.encode()).hexdigest()[:8]}"
        spec = importlib.util.spec_from_file_location(mod_name, rp)
        if spec is None or spec.loader is None:
            raise RuntimeError(f"Cannot load plugin module from {rp}")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        if hasattr(mod, "register"):
            pdata = mod.register()
        elif hasattr(mod, "PLUGIN"):
            pdata = mod.PLUGIN
        else:
            raise ValueError(f"Plugin {rp} must define register() returning a spec dict or a PLUGIN dict")
        self.register_dict(pdata, origin=f"file:{rp}")

    def load_manifest(self, manifest_path: str) -> list[str]:
        with open(manifest_path, encoding="utf-8") as f:
            m = json.load(f)
        base = os.path.dirname(os.path.abspath(manifest_path))
        loaded, errors = [], []
        for entry in m.get("plugins", []):
            if not entry.get("enabled", True):
                continue
            p = entry["path"]
            full = p if os.path.isabs(p) else os.path.join(base, p)
            try:
                self.load_file(full)
                loaded.append(full)
            except Exception as e:
                errors.append(f"{full}: {e}")
        if errors:
            raise RuntimeError("Some plugins failed to load: " + "; ".join(errors))
        return loaded

    def list_plugins(self) -> list[dict[str, Any]]:
        return [
            {
                "name": p["name"], "version": p["version"], "origin": p["origin"],
                "hooks": sorted(p["hooks"].keys()), "safety_critical": p["safety_critical"],
                "enabled": p["name"] not in self.disabled,
            }
            for p in self.plugins
        ]

    def _call_hook(self, plugin: dict[str, Any], hook_name: str, ctx: dict[str, Any]) -> dict[str, Any]:
        fn = plugin["hooks"][hook_name]
        # Pass a deep copy so a plugin cannot mutate engine state in place behind our back
        safe_ctx = copy.deepcopy(ctx)
        # Never expose verified Arabic for editing
        if "verified_verses" in safe_ctx and isinstance(safe_ctx["verified_verses"], list):
            for v in safe_ctx["verified_verses"]:
                if isinstance(v, dict):
                    v.pop("quran_arabic", None)
        res = fn(safe_ctx)
        return res if isinstance(res, dict) else {}

    def run_hook(self, hook_name: str, ctx: dict[str, Any]) -> dict[str, Any]:
        """Run all registered plugins for a hook with monotonic-safety enforcement."""
        out: dict[str, Any] = {
            "warnings": [], "extra_tags": {}, "extra_failures": [],
            "blocks": [], "max_disposition": None, "errors": [],
        }
        for p in self.plugins:
            if p["name"] in self.disabled or hook_name not in p["hooks"]:
                continue
            try:
                r = self._call_hook(p, hook_name, ctx)
            except Exception as e:
                err_msg = f"Plugin {p['name']!r} raised on {hook_name}: {e}"
                out["errors"].append(err_msg)
                # Fail-closed on safety-critical verification gates; warn-only on intake/report
                if p["safety_critical"] and hook_name in ("verify", "furqan", "settle"):
                    out["blocks"].append(f"FAIL_CLOSED_PLUGIN_ERROR: {err_msg}")
                else:
                    out["warnings"].append(err_msg)
                continue

            for w in r.get("warnings", []) or []:
                out["warnings"].append(f"[{p['name']}] {w}")
            for b in r.get("blocks", []) or []:
                out["blocks"].append(f"[{p['name']}] {b}")
            for ef in r.get("extra_failures", []) or []:
                out["extra_failures"].append(f"[{p['name']}] {ef}")

            # Certainty restriction: monotonic — only allow downgrades, ignore upgrade attempts
            md = r.get("max_disposition")
            if md:
                md = str(md).upper()
                order = {"MARDUD": 0, "TAWAQQUF": 1, "ZANN": 2, "QATI": 3}
                if md in ("MARDUD", "TAWAQQUF", "ZANN"):
                    if out["max_disposition"] is None or order[md] < order[out["max_disposition"]]:
                        out["max_disposition"] = md
                elif md == "QATI":
                    # Ignore attempts to upgrade/force QATI via plugin (monotonic-safety contract)
                    out["warnings"].append(
                        f"[{p['name']}] Ignored max_disposition='QATI' upgrade attempt — plugins may only restrict certainty, never elevate it (monotonic-safety)."
                    )

            # Explicitly ignore any attempt to set force_pass / override_f1 / override built-in pass
            for forbidden_key in ("force_pass", "override_f1", "override_gate", "set_disposition"):
                if forbidden_key in r:
                    out["warnings"].append(
                        f"[{p['name']}] Neutralized forbidden key '{forbidden_key}' — plugins cannot override built-in F1-F4 gates or directly set dispositions."
                    )
        return out


BUILTIN_SDK_GUIDE_SUMMARY = (
    "Monotonic-safety contract: plugins add checks and restrictions only. They cannot override F1 "
    "(Wahy boundary) hard blocks, convert FAIL into PASS, or promote ZANN to QATI. Plugin may set "
    "max_disposition in {'ZANN','TAWAQQUF','MARDUD'} to restrict certainty further."
)
