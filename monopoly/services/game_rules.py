from monopoly.models.player import Player
from monopoly.models.property import Property
from monopoly.models.transaction import Transaction
from monopoly.database import db
from .dice import roll_dice
from monopoly.board import BOARD_SPACES

# Helper: get property by board id
def get_space(space_id):
    return Property.query.get(space_id)

def move_player_and_handle(player_id, steps):
    player = Player.query.get(player_id)
    if not player:
        return {"error": "player not found"}, 404

    old_pos = player.position
    new_pos = (old_pos + steps) % 40

    # passing GO?
    passed_go = new_pos < old_pos
    if passed_go:
        player.balance += 200
        t = Transaction(player_id=player.id, property_id=None, amount=200, type="pass_go")
        db.session.add(t)

    # move
    player.position = new_pos

    # landing logic
    space = get_space(new_pos)
    event = {"landed": None, "rent_paid": None, "go_to_jail": False}

    if space:
        event["landed"] = space.to_dict()
        # Go to jail check: space id 30 -> go to jail
        if space.id == 30:
            # move player to jail (position 10)
            player.position = 10
            player.in_jail = True
            player.jail_turns = 0
            event["go_to_jail"] = True
        else:
            # if property and owned by someone else -> pay rent
            if space.owner_id and space.owner_id != player.id:
                rent = space.rent or int((space.price or 0) * 0.1)
                owner = Player.query.get(space.owner_id)
                # protect negatives
                if player.balance < rent:
                    # allow negative balance for now (simple)
                    pass
                player.balance -= rent
                owner.balance += rent
                t = Transaction(player_id=player.id, property_id=space.id, amount=rent, type="rent")
                db.session.add(t)
                event["rent_paid"] = {"amount": rent, "owner_id": owner.id}
            # if unowned nothing automatic (frontend may call buy)
    db.session.commit()
    return {"player": player.to_dict(), "event": event}, 200

def buy_property(player_id, property_id):
    player = Player.query.get(player_id)
    prop = Property.query.get(property_id)
    if not player or not prop:
        return {"error": "missing player or property"}, 404
    if prop.owner_id:
        return {"error": "property already owned"}, 400
    price = prop.price or 0
    if player.balance < price:
        return {"error": "insufficient funds"}, 400
    player.balance -= price
    prop.owner_id = player.id
    t = Transaction(player_id=player.id, property_id=prop.id, amount=price, type="purchase")
    db.session.add(t)
    db.session.commit()
    return {"player": player.to_dict(), "property": prop.to_dict()}, 200

def pay_rent(player_id, property_id):
    player = Player.query.get(player_id)
    prop = Property.query.get(property_id)
    if not player or not prop or not prop.owner_id:
        return {"error": "invalid request"}, 400
    owner = Player.query.get(prop.owner_id)
    rent = prop.rent or int((prop.price or 0) * 0.1)
    player.balance -= rent
    owner.balance += rent
    t = Transaction(player_id=player.id, property_id=prop.id, amount=rent, type="rent")
    db.session.add(t)
    db.session.commit()
    return {"payer": player.to_dict(), "owner": owner.to_dict(), "amount": rent}, 200

# simple attempt to get out of jail
def attempt_get_out(player_id, pay_fine=False):
    player = Player.query.get(player_id)
    if not player:
        return {"error": "player not found"}, 404
    if not player.in_jail:
        return {"error": "player not in jail"}, 400

    if pay_fine:
        fine = 50
        if player.balance < fine:
            return {"error": "insufficient funds to pay fine"}, 400
        player.balance -= fine
        player.in_jail = False
        player.jail_turns = 0
        db.session.commit()
        return {"result": "paid_fine", "player": player.to_dict()}, 200

    # roll dice and check doubles
    d1, d2 = roll_dice()
    if d1 == d2:
        player.in_jail = False
        player.jail_turns = 0
        # move them by the sum
        old_pos = player.position
        new_pos = (old_pos + d1 + d2) % 40
        player.position = new_pos
        db.session.commit()
        return {"result": "rolled_doubles", "dice": [d1, d2], "player": player.to_dict()}, 200
    else:
        player.jail_turns = (player.jail_turns or 0) + 1
        db.session.commit()
        return {"result": "still_in_jail", "dice": [d1, d2], "jail_turns": player.jail_turns}, 200
