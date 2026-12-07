"""Quiz scoring, Smart feedback, coins, badges and the AI tutor fallback (FR-10 to FR-17)."""
from conftest import answers_for, topic_ids


def submit(client, headers, topic_id, body):
    return client.post(f"/api/topics/{topic_id}/submit", json=body, headers=headers)


def test_quiz_must_be_fully_answered(client, db, family):
    t = topic_ids(db)[0]
    body = answers_for(db, t, 5)
    body["answers"] = body["answers"][:4]
    r = submit(client, family["student_h"], t, body)
    assert r.status_code == 400
    assert "answer every question" in r.json()["detail"]


def test_quiz_answers_do_not_leak_correct_option(client, db, family):
    t = topic_ids(db)[0]
    quiz = client.get(f"/api/topics/{t}/quiz", headers=family["student_h"]).json()
    assert "is_correct" not in str(quiz)


def test_score_and_first_completion_coins(client, db, family):
    t = topic_ids(db)[0]
    r = submit(client, family["student_h"], t, answers_for(db, t, 3))
    data = r.json()
    assert r.status_code == 200
    assert (data["score"], data["percentage"]) == (3, 60)
    assert data["coins_earned"] == 10          # first completion only
    assert data["weak_topics"][0]["best_percentage"] == 60


def test_great_score_bonus_and_first_quiz_badge(client, db, family):
    t = topic_ids(db)[0]
    data = submit(client, family["student_h"], t, answers_for(db, t, 5)).json()
    assert data["coins_earned"] == 15          # 10 + 5 for 80% or more
    assert any(b["code"] == "first_quiz" for b in data["new_badges"])
    assert data["strong_topics"][0]["best_percentage"] == 100


def test_improvement_bonus_once_per_day(client, db, family):
    t = topic_ids(db)[0]
    h = family["student_h"]
    submit(client, h, t, answers_for(db, t, 2))                       # 40%: +10
    assert submit(client, h, t, answers_for(db, t, 3)).json()["coins_earned"] == 5   # beat best: +5
    assert submit(client, h, t, answers_for(db, t, 4)).json()["coins_earned"] == 0   # again today: 0


def test_repeating_same_score_earns_nothing(client, db, family):
    t = topic_ids(db)[0]
    h = family["student_h"]
    submit(client, h, t, answers_for(db, t, 5))
    assert submit(client, h, t, answers_for(db, t, 5)).json()["coins_earned"] == 0


def test_daily_cap_of_50_coins(client, db, family):
    h = family["student_h"]
    earned = 0
    last = None
    for t in topic_ids(db):                    # 4 topics x 15 = 60 deserved
        last = submit(client, h, t, answers_for(db, t, 5)).json()
        earned += last["coins_earned"]
    assert earned == 50
    assert last["coin_message"] and "50-coin limit" in last["coin_message"]
    assert client.get("/api/coins/me", headers=h).json()["balance"] == 50


def test_balance_equals_sum_of_ledger(client, db, family):
    from sqlalchemy import func
    from app import models
    t = topic_ids(db)[1]
    h = family["student_h"]
    submit(client, h, t, answers_for(db, t, 5))
    balance = client.get("/api/coins/me", headers=h).json()["balance"]
    me = client.get("/api/auth/me", headers=h).json()
    total = db.query(func.sum(models.CoinTransaction.amount)).filter_by(student_id=me["id"]).scalar()
    assert balance == total == 15


def test_subject_star_badge(client, db, family):
    from app import models
    h = family["student_h"]
    english = db.query(models.Subject).filter_by(name="English").one()
    new = []
    for topic in english.topics:
        new += submit(client, h, topic.id, answers_for(db, topic.id, 5)).json()["new_badges"]
    assert any(b["code"] == "english_star" for b in new)


def test_ai_tutor_falls_back_safely(client, db, family):
    t = topic_ids(db)[0]
    r = client.post("/api/tutor/ask", json={"question": "What is a noun?", "topic_id": t},
                    headers=family["student_h"])
    assert r.status_code == 200
    assert r.json()["used_fallback"] is True


def test_ai_tutor_rejects_empty_question(client, db, family):
    r = client.post("/api/tutor/ask", json={"question": "  ", "topic_id": topic_ids(db)[0]},
                    headers=family["student_h"])
    assert r.status_code == 400
