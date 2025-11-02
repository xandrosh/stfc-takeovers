KEYWORD_ALLOWED_ALLIANCE_STATUS = ['us', 'ally', 'neutral', 'enemy']
KEYWORD_DEFEND_ALLIANCE_STATUS = ['us', 'ally']

class Alliance:
    def __init__(self, name, status) -> None:
        self.name = name

        assert status in KEYWORD_ALLOWED_ALLIANCE_STATUS

        self.defend = False
        if status in KEYWORD_DEFEND_ALLIANCE_STATUS:
            self.defend = True


class AllyMgr:
    def __init__(self) -> None:
        self.ally_dict = {}

        return

    def addAlly(self, new_ally) -> None:
        assert isinstance(new_ally, Alliance)
        # TODO store as dictionary indexed by name
        self.ally_dict[new_ally.name] = new_ally

    def getAllyDefend(self, name) -> bool:
        # Safely return whether an ally will defend.
        # If the alliance name is unknown, return False instead of raising.
        ally = self.ally_dict.get(name)
        if ally is None:
            return False
        return ally.defend
