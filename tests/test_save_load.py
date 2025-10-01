def test_save_and_load_game(client, app):
    # create some players
    client.post("/player/", json={"name": "Alice"})
    client.post("/player/", json={"name": "Bob"})
    # buy a property to change DB
    # make sure property exists
    props = client.get("/property/").get_json()
    if props:
        first_prop = props[0]
        client.post("/property/buy", json={"player_id": 1, "property_id": first_prop["id"]})

    # export
    res = client.get("/game/save")
    assert res.status_code == 200
    state = res.get_json()
    assert "players" in state and "properties" in state

    # now load: simulate wipe by posting to /game/load with the exported state
    # first, mutate DB to ensure load actually restores
    client.post("/player/", json={"name": "Charlie"})
    # load
    res2 = client.post("/game/load", json=state)
    assert res2.status_code == 200
    # fetch players after load - should match exported players
    players_after = client.get("/player/").get_json()
    assert len(players_after) == len(state["players"])
    names_after = set(p["name"] for p in players_after)
    names_expected = set(p["name"] for p in state["players"])
    assert names_after == names_expected
