def test_add_and_list_players(client):
    res = client.post("/player/", json={"name": "Alice"})
    assert res.status_code == 200
    data = res.get_json()
    assert data["name"] == "Alice"
    # list
    res2 = client.get("/player/")
    assert res2.status_code == 200
    players = res2.get_json()
    assert any(p["name"] == "Alice" for p in players)

def test_list_properties_empty(client):
    res = client.get("/property/")
    assert res.status_code == 200
    props = res.get_json()
    assert isinstance(props, list)
