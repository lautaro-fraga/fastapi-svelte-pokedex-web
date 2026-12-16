import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session

from core.dependencies import get_database, get_session
from database import Database
from main import app


@pytest.fixture()
def seeded_client(seeded_engine):
    db_instance = Database()

    def override_get_database() -> Database:
        return db_instance

    def override_get_session():
        with Session(seeded_engine) as session:
            yield session

    app.dependency_overrides[get_database] = override_get_database
    app.dependency_overrides[get_session] = override_get_session
    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.clear()


def test_full_team_lifecycle_e2e(seeded_client: TestClient):
    # 1. Create team in Gen 5
    create_resp = seeded_client.post(
        "/teams/", json={"name": "E2E Squad", "generation_id": 5}
    )
    assert create_resp.status_code == 201
    team = create_resp.json()
    team_id = team["id"]
    assert team["name"] == "E2E Squad"
    assert team["generation"] == {"id": 5, "name": "Generation V"}
    assert team["members"] == []

    # 2. Add 6 members (Bulbasaur id=1 and Amoonguss id=591)
    for i in range(5):
        resp = seeded_client.post(
            f"/teams/{team_id}/members/",
            json={"pokemon_id": 1, "nickname": f"Bulba-{i}"},
        )
        assert resp.status_code == 201
        assert resp.json()["id"] == i + 1

    sixth_resp = seeded_client.post(
        f"/teams/{team_id}/members/",
        json={"pokemon_id": 591, "nickname": "Shroom"},
    )
    assert sixth_resp.status_code == 201
    assert sixth_resp.json()["id"] == 6
    assert sixth_resp.json()["pokemon"]["name"] == "amoonguss"

    # 3. Add move to member 1 (move 22 = Látigo Cepa)
    move_resp = seeded_client.post(
        f"/teams/{team_id}/members/1/moves", json={"move_id": 22}
    )
    assert move_resp.status_code == 201
    assert move_resp.json()[0]["id"] == 22

    # 4. Change generation: invalid (Gen 1 < Amoonguss Gen 5) -> 400, valid (Gen 6) -> 200
    bad_gen_resp = seeded_client.put(
        f"/teams/{team_id}", json={"name": "E2E Squad", "generation_id": 1}
    )
    assert bad_gen_resp.status_code == 400

    good_gen_resp = seeded_client.put(
        f"/teams/{team_id}", json={"name": "E2E Squad Gen6", "generation_id": 6}
    )
    assert good_gen_resp.status_code == 200
    assert good_gen_resp.json()["name"] == "E2E Squad Gen6"
    assert good_gen_resp.json()["generation"] == {"id": 6, "name": "Generation VI"}

    # 5. Edit member 1 (move 22 = Látigo Cepa, 230 = Dulce Aroma)
    edit_resp = seeded_client.put(
        f"/teams/{team_id}/members/1/",
        json={"nickname": "Bulba Edited", "moves": [22, 230]},
    )
    assert edit_resp.status_code == 200
    assert edit_resp.json()["nickname"] == "Bulba Edited"
    assert [m["id"] for m in edit_resp.json()["moves"]] == [22, 230]

    # 6. Delete member 6
    del_member_resp = seeded_client.delete(f"/teams/{team_id}/members/6/")
    assert del_member_resp.status_code == 200
    assert del_member_resp.json()["id"] == 6

    # 7. Show team and verify final state
    show_resp = seeded_client.get(f"/teams/{team_id}")
    assert show_resp.status_code == 200
    assert len(show_resp.json()["members"]) == 5
    assert show_resp.json()["members"][0]["nickname"] == "Bulba Edited"

    # 8. Delete team
    del_team_resp = seeded_client.delete(f"/teams/{team_id}")
    assert del_team_resp.status_code == 200
    assert del_team_resp.json()["id"] == team_id
    assert seeded_client.get(f"/teams/{team_id}").status_code == 404
