"""One parent, many students (FR-05, FR-18, FR-20).

users.parent_id is a one-to-many link: every sibling registers with the same
parent username, and the parent dashboard returns one progress card per child.
"""
import pytest

from conftest import answers_for, login, register, topic_ids, unique


def register_child(client, parent_username, full_name):
    username = unique("kid")
    r = client.post("/api/auth/register", json={
        "full_name": full_name, "username": username, "password": "secret123",
        "role": "student", "parent_username": parent_username})
    assert r.status_code == 201, r.text
    return username


@pytest.fixture
def big_family(client):
    """One parent with three children: Sara, Ali and Hira."""
    parent = register(client, "parent")
    kids = {name: register_child(client, parent, name) for name in ("Sara", "Ali", "Hira")}
    return {
        "parent_h": login(client, parent),
        "kids_h": {name: login(client, u) for name, u in kids.items()},
    }


def children_by_name(client, parent_h):
    r = client.get("/api/parent/children", headers=parent_h)
    assert r.status_code == 200
    return {c["student_name"]: c for c in r.json()}


def test_parent_sees_all_three_children(client, big_family):
    kids = children_by_name(client, big_family["parent_h"])
    assert set(kids) == {"Sara", "Ali", "Hira"}


def test_each_child_progress_is_kept_separate(client, db, big_family):
    h = big_family["kids_h"]
    t = topic_ids(db)[0]
    client.post(f"/api/topics/{t}/submit", json=answers_for(db, t, 5), headers=h["Sara"])  # 100%
    client.post(f"/api/topics/{t}/submit", json=answers_for(db, t, 2), headers=h["Ali"])   # 40%
    # Hira takes no quiz

    kids = children_by_name(client, big_family["parent_h"])
    assert (kids["Sara"]["average_percentage"], kids["Sara"]["coin_balance"]) == (100, 15)
    assert (kids["Ali"]["average_percentage"], kids["Ali"]["coin_balance"]) == (40, 10)
    assert (kids["Hira"]["average_percentage"], kids["Hira"]["coin_balance"]) == (None, 0)
    assert len(kids["Sara"]["recent_attempts"]) == 1
    assert kids["Hira"]["recent_attempts"] == []


def test_new_sibling_appears_on_existing_parent_dashboard(client, big_family):
    me = client.get("/api/auth/me", headers=big_family["parent_h"]).json()
    register_child(client, me["username"], "Zain")
    assert len(children_by_name(client, big_family["parent_h"])) == 4


def test_one_reward_list_serves_all_children(client, db, big_family):
    h = big_family["kids_h"]
    for t in topic_ids(db)[:3]:                       # Sara and Ali each earn 45 coins
        for name in ("Sara", "Ali"):
            client.post(f"/api/topics/{t}/submit", json=answers_for(db, t, 5), headers=h[name])
    r = client.post("/api/parent/rewards", headers=big_family["parent_h"],
                    json={"title": "Park trip", "emoji": "📚", "coin_cost": 40})
    assert r.status_code == 201, r.text
    reward = r.json()

    for name in ("Sara", "Ali"):                      # both children see the same reward
        titles = [r["title"] for r in client.get("/api/rewards", headers=h[name]).json()["rewards"]]
        assert "Park trip" in titles

    sara_req = client.post(f"/api/rewards/{reward['id']}/request", headers=h["Sara"]).json()
    client.post(f"/api/rewards/{reward['id']}/request", headers=h["Ali"])
    pending = client.get("/api/parent/rewards", headers=big_family["parent_h"]).json()["requests"]
    assert sorted(r["student_name"] for r in pending) == ["Ali", "Sara"]   # parent knows who asked

    # Approving Sara's request takes coins from Sara only
    client.post(f"/api/parent/redemptions/{sara_req['id']}/approve", headers=big_family["parent_h"])
    kids = children_by_name(client, big_family["parent_h"])
    assert kids["Sara"]["coin_balance"] == 5
    assert kids["Ali"]["coin_balance"] == 45


def test_children_of_other_parents_stay_hidden(client, big_family):
    other_parent = register(client, "parent")
    register_child(client, other_parent, "Stranger")
    kids = children_by_name(client, big_family["parent_h"])
    assert "Stranger" not in kids
    assert len(kids) == 3


def test_sibling_cannot_see_parent_dashboard(client, big_family):
    r = client.get("/api/parent/children", headers=big_family["kids_h"]["Sara"])
    assert r.status_code == 403
