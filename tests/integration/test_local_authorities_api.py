from tests.helpers import API, make_gov, make_village, payload

COUNCIL = {
    "name_ar": "بلدية قلقيلية",
    "name_en": "Qalqilya Municipality",
    "authority_type": "municipality",
}


def make_authority(client, admin, **overrides):
    r = client.post(
        f"{API}/local-authorities", json={**COUNCIL, **overrides}, headers=admin
    )
    assert r.status_code == 201, r.text
    return r.json()["id"]


def test_requires_authentication_and_admin_for_creation(client, auth_headers):
    admin, editor, viewer = (
        auth_headers("admin"),
        auth_headers("editor"),
        auth_headers("viewer"),
    )

    assert client.get(f"{API}/local-authorities").status_code == 401
    assert (
        client.post(
            f"{API}/local-authorities", json=COUNCIL, headers=viewer
        ).status_code
        == 403
    )
    assert (
        client.post(
            f"{API}/local-authorities", json=COUNCIL, headers=editor
        ).status_code
        == 403
    )

    created = client.post(f"{API}/local-authorities", json=COUNCIL, headers=admin)
    assert created.status_code == 201
    assert created.json()["authority_type"] == "municipality"

    listed = client.get(f"{API}/local-authorities", headers=viewer)
    assert listed.status_code == 200
    assert [a["name_ar"] for a in listed.json()] == ["بلدية قلقيلية"]


def test_duplicate_name_and_invalid_type_are_rejected(client, auth_headers):
    admin = auth_headers("admin")
    make_authority(client, admin)

    dup = client.post(f"{API}/local-authorities", json=COUNCIL, headers=admin)
    assert dup.status_code == 409 and dup.json()["code"] == "CONFLICT"

    bad = client.post(
        f"{API}/local-authorities",
        json={**COUNCIL, "name_ar": "x", "authority_type": "kingdom"},
        headers=admin,
    )
    assert bad.status_code == 422 and bad.json()["code"] == "VALIDATION_ERROR"


def test_village_can_reference_a_local_authority(client, auth_headers):
    admin, editor = auth_headers("admin"), auth_headers("editor")
    gov = make_gov(client, admin)
    authority = make_authority(client, admin)

    without = make_village(client, editor, gov, slug="no-authority")
    assert without["local_authority"] is None

    village = make_village(client, editor, gov, local_authority_id=authority)
    assert village["local_authority"]["id"] == authority
    assert village["local_authority"]["name_ar"] == "بلدية قلقيلية"

    fetched = client.get(f"{API}/villages/{village['id']}", headers=editor).json()
    assert fetched["local_authority"]["authority_type"] == "municipality"


def test_unknown_local_authority_is_rejected(client, auth_headers):
    admin, editor = auth_headers("admin"), auth_headers("editor")
    gov = make_gov(client, admin)

    r = client.post(
        f"{API}/villages", json=payload(gov, local_authority_id=999), headers=editor
    )
    assert r.status_code == 422
    assert r.json()["details"][0]["field"] == "local_authority_id"

    village = make_village(client, editor, gov)
    r = client.patch(
        f"{API}/villages/{village['id']}",
        json={"local_authority_id": 999},
        headers=editor,
    )
    assert r.status_code == 422


def test_changing_and_clearing_the_authority_is_audited(client, auth_headers):
    admin, editor = auth_headers("admin"), auth_headers("editor")
    gov = make_gov(client, admin)
    authority = make_authority(client, admin)
    village = make_village(client, editor, gov)
    vid = village["id"]

    set_ = client.patch(
        f"{API}/villages/{vid}", json={"local_authority_id": authority}, headers=editor
    )
    assert set_.status_code == 200 and set_.json()["local_authority"]["id"] == authority

    logs = client.get(
        f"{API}/audit-logs?entity_type=village&entity_id={vid}", headers=admin
    ).json()
    assert logs["items"][0]["changes"] == {
        "before": {"local_authority_id": None},
        "after": {"local_authority_id": authority},
    }

    cleared = client.patch(
        f"{API}/villages/{vid}", json={"local_authority_id": None}, headers=editor
    )
    assert cleared.status_code == 200 and cleared.json()["local_authority"] is None

    created_log = client.get(
        f"{API}/audit-logs?entity_type=local_authority&entity_id={authority}",
        headers=admin,
    ).json()
    assert created_log["total"] == 1 and created_log["items"][0]["action"] == "create"
