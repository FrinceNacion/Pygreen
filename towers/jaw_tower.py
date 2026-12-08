from entities.Tower import Tower

class JawTower(Tower):

    def __init__(self, slot_id, position, tower_configs=None):
        super().__init__(slot_id, position, tower_configs)
        self.set_tower_properties(
            name="Jaw Tower",
            damage=25,
            range=100,  # Pixels.
            cooldown=1000,  # Milliseconds between attacks.
        )
