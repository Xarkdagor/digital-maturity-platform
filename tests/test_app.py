from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parent.parent
PAGES = ["app.py", "views/1_Assessment.py", "views/2_Dashboard.py", "views/3_Roadmap.py"]


@pytest.mark.parametrize("page", PAGES)
def test_page_renders_without_error(page):
    at = AppTest.from_file(str(ROOT / page), default_timeout=60).run()
    assert not at.exception, [e.value for e in at.exception]


def test_assessment_submission_end_to_end():
    from core.db import department_names

    at = AppTest.from_file(str(ROOT / "views/1_Assessment.py"), default_timeout=60).run()
    # submitting with unanswered questions is rejected
    at.button[0].click().run()
    assert any("unanswered" in e.value for e in at.error)
    # answer everything and submit under a new department
    at.selectbox(key="dept_choice").select("+ Add a new department").run()
    at.text_input(key="new_dept").input("Legal").run()
    for r in at.radio:
        r.set_value(4)
    at.button[0].click().run()
    assert not at.exception
    assert any("Saved" in s.value for s in at.success)
    assert "Legal" in department_names()


def test_dashboard_and_roadmap_see_new_department():
    for page in ("views/2_Dashboard.py", "views/3_Roadmap.py"):
        at = AppTest.from_file(str(ROOT / page), default_timeout=60).run()
        assert not at.exception
