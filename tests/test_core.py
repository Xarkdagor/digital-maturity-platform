import pandas as pd
import pytest

from core import db
from core.framework import FRAMEWORK, all_questions, level_for
from core.roadmap import add_roi, build_roadmap, roi_summary
from core.scoring import dimension_scores, heatmap_matrix, overall_scores, subarea_scores


@pytest.fixture(scope="module")
def responses():
    from data.simulate import PROFILES

    db.ensure_db()
    df = db.responses_df()
    # other tests add departments to the shared test database; keep the simulated ones only
    return df[df["department"].isin(PROFILES)].reset_index(drop=True)


def test_levels():
    assert level_for(1.0) == "Initial"
    assert level_for(2.99) == "Developing"
    assert level_for(3.0) == "Defined"
    assert level_for(4.0) == "Managed"
    assert level_for(4.5) == "Optimised"


def test_question_bank_is_complete():
    qs = list(all_questions())
    assert len(qs) == 48
    assert [q[0] for q in qs] == list(range(1, 49))
    assert len(FRAMEWORK) == 3


def test_seed_data(responses):
    assert responses["department"].nunique() == 8
    assert responses["score"].between(1, 5).all()
    assert len(responses) == 8 * 3 * 48


def test_scores_roll_up(responses):
    sub = subarea_scores(responses)
    dim = dimension_scores(responses)
    overall = overall_scores(responses)
    assert len(sub) == 8 * 12 and len(dim) == 8 * 3 and len(overall) == 8
    fin = dim[dim.department == "Finance"].set_index("dimension")["score"]
    assert fin["Technology"] < 2.5 < fin["People"]  # the simulated Finance story
    manual = sub[(sub.department == "IT") & (sub.dimension == "People")]["score"].mean()
    assert dim[(dim.department == "IT") & (dim.dimension == "People")]["score"].iloc[0] == pytest.approx(manual)
    assert list(heatmap_matrix(responses).columns) == ["People", "Process", "Technology"]


def test_roadmap_rules(responses):
    sub = subarea_scores(responses)
    rm = build_roadmap(sub, target=3.5)
    assert (rm["gap"] > 0).all()
    assert set(rm["horizon"]) <= {"Quick Win", "Medium", "Long-term"}
    for _, grp in rm.groupby("department"):
        assert list(grp["priority"]) == sorted(grp["priority"], reverse=True)
        assert list(grp["rank"]) == list(range(1, len(grp) + 1))
    # a higher target can only add actions
    assert len(build_roadmap(sub, 4.5)) >= len(rm)
    assert build_roadmap(sub, 1.0).empty


def test_roi(responses):
    rm = add_roi(build_roadmap(subarea_scores(responses), 3.5), hourly_rate=30)
    assert (rm["annual_benefit"] > 0).all()
    assert (rm["net_3yr"] == rm["annual_benefit"] * 3 - rm["cost"]).all()
    summary = roi_summary(rm)
    assert summary["cost"].sum() == rm["cost"].sum()
    # benefit scales with the hourly rate
    assert add_roi(rm, 60)["annual_benefit"].sum() == pytest.approx(2 * rm["annual_benefit"].sum(), rel=0.01)


def test_save_assessment_validates():
    full = {qid: 3 for qid, *_ in all_questions()}
    aid = db.save_assessment("QA Team", "Tester", full)
    assert aid > 0 and "QA Team" in db.department_names()
    with pytest.raises(ValueError):
        db.save_assessment("QA Team", "x", {1: 3})
    with pytest.raises(ValueError):
        db.save_assessment("QA Team", "x", {**full, 1: 9})
    with pytest.raises(ValueError):
        db.save_assessment("  ", "x", full)


def test_indian_number_format():
    from core.format import inr, inr_short

    assert inr(1234567) == "₹12,34,567"
    assert inr(999) == "₹999"
    assert inr(100000) == "₹1,00,000"
    assert inr(-250000) == "-₹2,50,000"
    assert inr_short(25000000) == "₹2.50 Cr"
    assert inr_short(1240000) == "₹12.4 L"


def test_department_names_ignore_case_and_spaces(tmp_path):
    path = tmp_path / "t.db"
    db.ensure_db(path)
    before = db.department_names(path)
    full = {qid: 3 for qid, *_ in all_questions()}
    for name in ("finance", " FINANCE ", "customer  support"):
        db.save_assessment(name, "x", full, path)
    assert db.department_names(path) == before


@pytest.mark.parametrize("position", [0, 4])
def test_framework_edits_keep_answers_in_their_subarea(tmp_path, monkeypatch, position):
    path = tmp_path / "t.db"
    db.ensure_db(path)
    before = db.responses_df(path)
    edited = list(FRAMEWORK["People"]["Digital skills"])
    edited[1] = "Reworded question."
    edited.insert(position, "Added question.")
    monkeypatch.setitem(FRAMEWORK["People"], "Digital skills", edited)
    db.ensure_db(path)
    pd.testing.assert_frame_equal(db.responses_df(path), before)
    qs = list(all_questions())
    answers = {n: 5 if sub == "Digital skills" else 1 for n, _, sub, _ in qs}
    aid = db.save_assessment("Edited", "x", answers, path)
    new = db.responses_df(path).query("assessment_id == @aid")
    assert len(new) == 49
    assert ((new["score"] == 5) == (new["subarea"] == "Digital skills")).all()
    with db.connect(path) as conn:
        texts = [r[0] for r in conn.execute("SELECT text FROM questions")]
    assert "Reworded question." in texts and "Added question." in texts
