"""Parent rewards and redemptions (FR-19 to FR-21)."""
from conftest import answers_for, topic_ids


def earn(client, db, headers, n_topics):
    for t in topic_ids(db)[:n_topics]:
        client.post(f"/api/topics/{t}/submit", json=answers_for(db, t, 5), headers=headers)


def add_reward(client, family, cost, title="Storybook"):
    r = client.post("/api/parent/rewards", json={"title": title, "emoji": "📚", "coin_cost": cost},
                    headers=family["parent_h"])
    return r


def test_reward_cost_must_be_10_to_5000(client, family):
    assert add_reward(client, family, 5).status_code == 400
    assert add_reward(client, family, 6000).status_code == 400
    assert add_reward(client, family, 40).status_code == 201


def test_cannot_request_without_enough_coins(client, family):
    reward = add_reward(client, family, 40).json()
    r = client.post(f"/api/rewards/{reward['id']}/request", headers=family["student_h"])
    assert r.status_code == 400


def test_approve_deducts_coins_once(client, db, family):
    earn(client, db, family["student_h"], 3)                      # 45 coins
    reward = add_reward(client, family, 40).json()
    req = client.post(f"/api/rewards/{reward['id']}/request", headers=family["student_h"]).json()
    view = client.get("/api/rewards", headers=family["student_h"]).json()
    assert (view["balance"], view["waiting"], view["available"]) == (45, 40, 5)   # held, not taken

    ok = client.post(f"/api/parent/redemptions/{req['id']}/approve", headers=family["parent_h"])
    assert ok.status_code == 200
    assert client.get("/api/coins/me", headers=family["student_h"]).json()["balance"] == 5
    again = client.post(f"/api/parent/redemptions/{req['id']}/approve", headers=family["parent_h"])
    assert again.status_code == 400                                # answered only once


def test_reject_takes_no_coins(client, db, family):
    earn(client, db, family["student_h"], 3)
    reward = add_reward(client, family, 40).json()
    req = client.post(f"/api/rewards/{reward['id']}/request", headers=family["student_h"]).json()
    client.post(f"/api/parent/redemptions/{req['id']}/reject", headers=family["parent_h"])
    assert client.get("/api/coins/me", headers=family["student_h"]).json()["balance"] == 45


def test_other_parent_cannot_approve(client, db, family):
    from conftest import login, register
    earn(client, db, family["student_h"], 3)
    reward = add_reward(client, family, 40).json()
    req = client.post(f"/api/rewards/{reward['id']}/request", headers=family["student_h"]).json()
    stranger = login(client, register(client, "parent"))
    assert client.post(f"/api/parent/redemptions/{req['id']}/approve", headers=stranger).status_code == 404
