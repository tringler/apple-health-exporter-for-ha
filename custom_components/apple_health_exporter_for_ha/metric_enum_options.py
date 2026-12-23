"""Enum option lists for labeled Apple Health metric sensors."""

from __future__ import annotations

from .activity_move_mode_state import ACTIVITY_MOVE_MODE_OPTIONS
from .appetite_changes_state import APPETITE_CHANGES_OPTIONS
from .biological_sex_state import BIOLOGICAL_SEX_OPTIONS
from .blood_type_state import BLOOD_TYPE_OPTIONS
from .category_presence_state import CATEGORY_PRESENCE_OPTIONS
from .category_present_state import CATEGORY_PRESENT_OPTIONS
from .cervical_mucus_quality_state import CERVICAL_MUCUS_QUALITY_OPTIONS
from .contraceptive_state import CONTRACEPTIVE_OPTIONS
from .fitzpatrick_skin_type_state import FITZPATRICK_SKIN_TYPE_OPTIONS
from .menopausal_state import MENOPAUSAL_STATE_OPTIONS
from .metric_enum_kind import metric_enum_kind
from .ovulation_test_result_state import OVULATION_TEST_RESULT_OPTIONS
from .pregnancy_test_result_state import PREGNANCY_TEST_RESULT_OPTIONS
from .progesterone_test_result_state import PROGESTERONE_TEST_RESULT_OPTIONS
from .reference_sex_state import REFERENCE_SEX_OPTIONS
from .symptom_severity_state import SYMPTOM_SEVERITY_OPTIONS
from .vaginal_bleeding_state import VAGINAL_BLEEDING_OPTIONS
from .wheelchair_use_state import WHEELCHAIR_USE_OPTIONS

_ENUM_OPTIONS_BY_KIND = {
    "activity_move_mode": ACTIVITY_MOVE_MODE_OPTIONS,
    "appetite_changes": APPETITE_CHANGES_OPTIONS,
    "biological_sex": BIOLOGICAL_SEX_OPTIONS,
    "blood_type": BLOOD_TYPE_OPTIONS,
    "category_presence": CATEGORY_PRESENCE_OPTIONS,
    "category_present": CATEGORY_PRESENT_OPTIONS,
    "cervical_mucus_quality": CERVICAL_MUCUS_QUALITY_OPTIONS,
    "contraceptive": CONTRACEPTIVE_OPTIONS,
    "fitzpatrick_skin_type": FITZPATRICK_SKIN_TYPE_OPTIONS,
    "menopausal_state": MENOPAUSAL_STATE_OPTIONS,
    "ovulation_test_result": OVULATION_TEST_RESULT_OPTIONS,
    "pregnancy_test_result": PREGNANCY_TEST_RESULT_OPTIONS,
    "progesterone_test_result": PROGESTERONE_TEST_RESULT_OPTIONS,
    "reference_sex": REFERENCE_SEX_OPTIONS,
    "symptom_severity": SYMPTOM_SEVERITY_OPTIONS,
    "vaginal_bleeding": VAGINAL_BLEEDING_OPTIONS,
    "wheelchair_use": WHEELCHAIR_USE_OPTIONS,
}


def metric_enum_options(metric_id: str) -> list[str] | None:
    """Return enum options for one metric, or None when the sensor is numeric."""
    kind = metric_enum_kind(metric_id)
    if kind is None:
        return None
    return list(_ENUM_OPTIONS_BY_KIND[kind])
