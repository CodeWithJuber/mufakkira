"""Core enums, constants, provenance grades and error types for Mufakkira.

Design rule: epistemic labels are computed by deterministic rules from provenance
and formal checks, never self-declared by the language model.
"""

from __future__ import annotations

import enum


class MufakkiraError(Exception):
    """Base engine error."""


class GateBlockedError(MufakkiraError):
    """Raised when an action is attempted before a mandatory stage gate has passed."""


class QuranUnavailableError(MufakkiraError):
    """Raised when exact Quranic Arabic cannot be retrieved from verified sources."""


class DataIntegrityError(MufakkiraError):
    """Raised when bundled verified data fails its SHA-256 integrity check."""


class PluginSafetyViolation(MufakkiraError):
    """Raised when an extension plugin attempts to weaken a built-in gate."""


class InputKind(str, enum.Enum):
    I1_WAHY = "I1_WAHY"
    I2_SENSE = "I2_SENSE"
    I3_FITRA_HABIT = "I3_FITRA_HABIT"
    I4_KHABAR = "I4_KHABAR"
    I5_INNER = "I5_INNER"


class CandKind(str, enum.Enum):
    PROPOSITION = "PROPOSITION"
    SYMBOL = "SYMBOL"
    CRAFT = "CRAFT"


class Disposition(str, enum.Enum):
    QATI = "QATI"            # D_Q: Qat'i / Yaqin (certain, proven)
    ZANN = "ZANN"            # D_Z: Zann (probable working hypothesis)
    TAKHYIL = "TAKHYIL"      # D_T: Takhyil / 'Ibra (valid as symbol/parable/craft, non-literal)
    TAWAQQUF = "TAWAQQUF"    # D_M (hold branch): suspend judgment pending evidence (W1)
    MARDUD = "MARDUD"        # D_M (reject branch) / O5: rejected, quarantined


class PremiseGrade(str, enum.Enum):
    WAHY_VERIFIED = "WAHY_VERIFIED"      # Engine-fetched Uthmani criterion text
    BURHANI = "BURHANI"                  # Demonstrative necessary premise (Ibn Rushd / Ibn Sina)
    TAJRIBI = "TAJRIBI"                  # Empirical observation / tajriba receipt
    MUSHAHADA = "MUSHAHADA"              # Personal witnessed certainty (non-transferable)
    MAQBUL = "MAQBUL"                    # Dialectical accepted premise
    MASHHUR = "MASHHUR"                  # Rhetorical commonly received premise
    MUTAKHAYYAL = "MUTAKHAYYAL"          # Imaginative / poetic premise (Ibn Rushd poetic)
    ZANNI = "ZANNI"                      # Conjecture (17:36)
    WAHM_ESTIMATE = "WAHM_ESTIMATE"      # Estimative wahm judgment (S2D, fallible)
    SOPHISTICAL = "SOPHISTICAL"          # Sophistical / deceiving premise (R4 hard fail)
    WASWAS = "WASWAS"                    # Intrusive whisper (114:4-5) - never a valid premise


# Grades that can never serve as premises for a settled rational output.
INVALID_PREMISE_GRADES = {PremiseGrade.SOPHISTICAL, PremiseGrade.WASWAS}

# Grades whose ceiling is Zann for public propositional claims (unless formal deduction
# from higher premises also holds and no invalid premise is present).
ZANNI_CAPPED_GRADES = {
    PremiseGrade.MAQBUL,
    PremiseGrade.MASHHUR,
    PremiseGrade.MUTAKHAYYAL,
    PremiseGrade.ZANNI,
    PremiseGrade.WAHM_ESTIMATE,
}

EXIT_LANES = (
    "TAWAQQUF",        # Suspend judgment (W1, Q 17:36)
    "SMALL_AMAL",      # Concrete small deed / bounded action (Iqbal deed-over-idea)
    "DHIKR_TAZKIYA",   # Heart/mirror reset (Q 91:9, 39:22; Ghazali)
    "SHURA",           # External human / qualified critic consultation (Q 42:38)
)

SHURA_VERDICTS = ("support", "revise", "reject")


def parse_enum(enum_cls, value, field_name="value"):
    if isinstance(value, enum_cls):
        return value
    try:
        return enum_cls(str(value).strip().upper())
    except ValueError:
        allowed = [e.value for e in enum_cls]
        raise ValueError(f"Invalid {field_name}={value!r}. Allowed: {allowed}") from None
