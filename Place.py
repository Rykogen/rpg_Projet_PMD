import time

DIRECTIONS = {
    "north": (0, 1),  "south": (0, -1),
    "east": (1, 0),   "west": (-1, 0),
    "n": (0, 1), "s": (0, -1), "e": (1, 0), "w": (-1, 0),
    "z": (0, 1), "q": (-1, 0), "d": (1, 0),
}


class Place:
    random_events = True

    def __init__(self, x, y, description):
        self.x = x
        self.y = y
        self.description = description
        
    def describe(self):
        time.sleep(0.5)
        print(self.description)


class Start(Place):
    random_events = False

    def __init__(self):
        super().__init__(0, 0, "in a forest, surrounded by trees")


class BossLair(Place):
    random_events = False

    def __init__(self):
        super().__init__(0, 3, "The King’s lair. The atmosphere grows heavy. There is no turning back.")
        
    def describe(self):
        for sentence in self.description.split(". "):
            print(sentence.rstrip(".") + ".", flush=True)
            time.sleep(1.5)


class Clearing(Place):
    def __init__(self):
        super().__init__(0, 1, "A clearing covered in ferns.")

class DarkWoods(Place):
    def __init__(self):
        super().__init__(0, 2, "Black, twisted trees; the silence is heavy.")

class TallTrees(Place):
    def __init__(self):
        super().__init__(1, 1, "Immense trees hide the sky.")

class WetCave(Place):
    def __init__(self):
        super().__init__(1, 2, "A damp cave where water droplets echo.")

class Stream(Place):
    def __init__(self):
        super().__init__(1, 0, "An icy stream winds between the stones.")

class CollapsedCave(Place):
    def __init__(self):
        super().__init__(2, 0, "A partially collapsed cave.")

class HollowOak(Place):
    def __init__(self):
        super().__init__(-1, 0, "An old, hollow oak tree stands before you.")

class Marsh(Place):
    def __init__(self):
        super().__init__(-2, 0, "A misty marsh where toads croak.")

class Pond(Place):
    def __init__(self):
        super().__init__(0, -1, "A pool of stagnant water; the air smells of silt.")


class Map:

    def __init__(self):
        self.places = [
            Start(), Clearing(), DarkWoods(), BossLair(),
            TallTrees(), WetCave(), Stream(), CollapsedCave(),
            HollowOak(), Marsh(), Pond(),
        ]

    def get_place(self, x, y):
        for place in self.places:
            if place.x == x and place.y == y:
                return place
        return None

    def exists(self, x, y):
        return self.get_place(x, y) is not None

    def move(self, place, command):
        command = command.lower().strip()
        if command.startswith("go "):
            command = command[3:].strip()
        if command not in DIRECTIONS:
            raise ValueError("invalid command")
        dx, dy = DIRECTIONS[command]
        nx, ny = place.x + dx, place.y + dy

        # The player tries to go beyond the map
        if not self.exists(nx, ny):
            return None
        return self.get_place(nx, ny)

    def explore(self, current=None):
        if current is None:
            current = self.places[0]
        current.describe()
        while True:
            cmd = input("> ").strip().lower()
            if cmd in ("quit", "menu"):
                return "quit"
            try:
                new_place = self.move(current, cmd)
            except ValueError:
                print("Invalid command! (go north / east / south / west)")
                continue
            if new_place is None:
                print("Trees block your way.")
                continue
            current = new_place
            current.describe()
            if isinstance(current, BossLair):
                return "The boss is here"


if __name__ == "__main__":
    result = Map().explore()
    print("End of exploration:", result)