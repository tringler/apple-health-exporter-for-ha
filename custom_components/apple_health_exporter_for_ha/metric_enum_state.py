"""Readable labels for Apple Health enum metrics."""

from __future__ import annotations

from .activity_move_mode_state import activity_move_mode_state
from .appetite_changes_state import appetite_changes_state
from .biological_sex_state import biological_sex_state
from .blood_type_state import blood_type_state
from .category_presence_state import category_presence_state
from .category_present_state import category_present_state
from .cervical_mucus_quality_state import cervical_mucus_quality_state
from .contraceptive_state import contraceptive_state
from .fitzpatrick_skin_type_state import fitzpatrick_skin_type_state
from .menopausal_state import menopausal_state
from .metric_enum_kind import metric_enum_kind
from .ovulation_test_result_state import ovulation_test_result_state
from .pregnancy_test_result_state import pregnancy_test_result_state
from .progesterone_test_result_state import progesterone_test_result_state
from .reference_sex_state import reference_sex_state
from .symptom_severity_state import symptom_severity_state
from .vaginal_bleeding_state import vaginal_bleeding_state
from .wheelchair_use_state import wheelchair_use_state

_ENUM_STATE_BY_KIND = {
    "activity_move_mode": activity_move_mode_state,
    "appetite_changes": appetite_changes_state,
    "biological_sex": biological_sex_state,
    "blood_type": blood_type_state,
    "category_presence": category_presence_state,
    "category_present": category_present_state,
    "cervical_mucus_quality": cervical_mucus_quality_state,
    "contraceptive": contraceptive_state,
    "fitzpatrick_skin_type": fitzpatrick_skin_type_state,
    "menopausal_state": menopausal_state,
    "ovulation_test_result": ovulation_test_result_state,
    "pregnancy_test_result": pregnancy_test_result_state,
    "progesterone_test_result": progesterone_test_result_state,
    "reference_sex": reference_sex_state,
    "symptom_severity": symptom_severity_state,
    "vaginal_bleeding": vaginal_bleeding_state,
    "wheelchair_use": wheelchair_use_state,
}


def metric_enum_state(metric_id: str, value: float) -> str | None:
    """Return the readable label for an enum metric, or None for numeric metrics."""
    kind = metric_enum_kind(metric_id)
    if kind is None:
        return None
    return _ENUM_STATE_BY_KIND[kind](value)
