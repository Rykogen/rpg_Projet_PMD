import random
import time

# characters
class Character:
    def __init__(self, name, hp, attack, defense, level):
        self.name = name
        self.hp = hp
        self.max_hp = hp
        self.attack = attack
        self.defense = defense
        self.level = level

    def display_stats(self):
        print("name :", self.name)
        print("hp :", self.hp)
        print("attack :", self.attack)
        print("defense :", self.defense)
        print("level :", self.level)

    def attack_target(self, target):
        damage = max(1, self.attack - target.defense)
        target.hp = max(0, target.hp - damage)
        print(self.name, "attacks", target.name)
        print("damage :", damage)
        print(target.name, "HP :", target.hp)

    def is_alive(self):
        return self.hp > 0

class player(Character):
    def __init__(self, name, hp, attack, defense, level):
        super().__init__(name, hp, attack, defense, level)
        self.xp = 0
        self.xp_required = 100 * self.level
        self.inventory = []
        self.weapons = [weapon("Knife", 5)]
        self.equipped_weapon = self.weapons[0]

    def display_stats(self):
        super().display_stats()
        print("xp :", self.xp)
        print("inventory :")
        self.show_inventory()
        print("weapons :")
        for w in self.weapons:
            w.display_stats()
        print("equipped weapon :", self.equipped_weapon.name)

    def add_item(self, item):
        self.inventory.append(item)

    def show_inventory(self):
        if len(self.inventory) == 0:
            print("Inventory is empty")
        else:
            for i in range(len(self.inventory)):
                print(i + 1, "-", self.inventory[i].name)

    def use_item(self, index):
        if 0 <= index < len(self.inventory):
            item = self.inventory[index]
            item.use(self)
            self.inventory.pop(index)
            return True
        else:
            print("Invalid item")
            return False

    def attack_target(self, target):
        damage = max(1, self.attack + self.equipped_weapon.damage - target.defense)
        target.hp = max(0, target.hp - damage)
        print(self.name, "attacks", target.name)
        print("Weapon :", self.equipped_weapon.name)
        print("damage :", damage)
        print(target.name, "HP :", target.hp)

    def add_weapon(self, weapon):
        self.weapons.append(weapon)
        print(weapon.name, "added to inventory")

    def equip_weapon(self, index):
        if 0 <= index < len(self.weapons):
            self.equipped_weapon = self.weapons[index]
            print("Equipped weapon :", self.equipped_weapon.name)
        else:
            print("Invalid weapon")

    def gain_xp(self, amount):
        self.xp += amount
        print("XP gained :", amount)
        while self.xp >= self.xp_required:
            self.xp -= self.xp_required
            self.level_up()

    def level_up(self):
        self.level += 1
        self.max_hp += 20
        self.attack += 5
        self.defense += 3

        self.hp = self.max_hp
        self.xp_required = 100 * self.level

        print("Level Up!")
        print("New level :", self.level)
        print("Maximum HP :", self.max_hp)
        print("Attack :", self.attack)
        print("Defense :", self.defense)

class monster(Character):
    def __init__(self, name, hp, attack, defense, level, xp_reward):
        super().__init__(name, hp, attack, defense, level)
        self.xp_reward = xp_reward

    def display_stats(self):
        super().display_stats()
        print("xp_reward :", self.xp_reward)

class boss(monster):
    def __init__(self, name, hp, attack, defense, level, xp_reward):
        super().__init__(name, hp, attack, defense, level, xp_reward)

    def display_stats(self):
        super().display_stats()

# items
class weapon:
    def __init__(self, name, damage):
        self.name = name
        self.damage = damage

    def display_stats(self):
        print("name :", self.name)
        print("damage :", self.damage)

class item:
    def __init__(self, name, value):
        self.name = name
        self.value = value

    def display_stats(self):
        print("name :", self.name)
        print("value :", self.value)

class potion(item):
    def __init__(self, name, value):
        super().__init__(name, value)

    def use(self, player):
        old_hp = player.hp
        player.hp = min(player.max_hp, player.hp + self.value)
        print("HP restored :", player.hp - old_hp)

class attack_boost(item):
    def __init__(self, name, value):
        super().__init__(name, value)

    def use(self, player):
        player.attack += self.value
        print("Attack increased by :", self.value)

class defense_boost(item):
    def __init__(self, name, value):
        super().__init__(name, value)

    def use(self, player):
        player.defense += self.value
        print("Defense increased by :", self.value)

# map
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
        super().__init__(0, 3, "The King's lair. The atmosphere grows heavy. There is no turning back.")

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

        if not self.exists(nx, ny):
            return None
        return self.get_place(nx, ny)

    def explore(self, hero, current=None):
        if current is None:
            current = self.places[0]
        current.describe()
        while True:
            cmd = input("> ").strip().lower()
            if cmd in ("quit", "menu"):
                return "quit"
            if cmd in ("stats", "stat"):
                hero.display_stats()
                continue
            if cmd in ("inventory", "inv", "i"):
                hero.show_inventory()
                continue
            try:
                new_place = self.move(current, cmd)
            except ValueError:
                print("Invalid command! (go north / east / south / west, stats, inventory, quit)")
                continue
            if new_place is None:
                print("Trees block your way.")
                continue

            previous = current
            current = new_place
            current.describe()

            result = random_event(hero, current)
            if result == "win":
                return "win"
            if result == "defeat":
                return "defeat"
            if result == "escape" and isinstance(current, BossLair):
                print("You run back out of the lair...")
                current = previous
                current.describe()

# combat
def combat(player, monster):
    original_attack = player.attack
    original_defense = player.defense

    result = None

    print("The combat begins!")
    print(monster.name, "Level :", monster.level)

    while player.is_alive() and monster.is_alive():

        print("\nChoose your action:")
        print("1 - Attack")
        print("2 - Use an item")
        print("3 - Escape")

        choice = input("Your choice: ")

        if choice == "1":
            player.attack_target(monster)

        elif choice == "2":
            player.show_inventory()

            if len(player.inventory) == 0:
                continue

            index = input("Choose an item (0 to cancel): ")

            if not index.isdecimal():
                print("Invalid choice")
                continue

            if int(index) == 0:
                continue

            if not player.use_item(int(index) - 1):
                continue

        elif choice == "3":
            print("You escaped!")
            result = "escape"
            break

        else:
            print("Invalid choice")
            continue

        if monster.is_alive():
            monster.attack_target(player)

        time.sleep(1)

    player.attack = original_attack
    player.defense = original_defense

    if result == "escape":
        return "escape"

    elif player.is_alive():
        print("Victory!")
        player.gain_xp(monster.xp_reward)
        return "victory"

    else:
        print("Defeat!")
        return "defeat"

# events
def generate_monster():
    monsters = [
        monster("Goblin", 50, 12, 5, 1, 25),
        monster("Wolf", 60, 15, 6, 2, 40),
        monster("Orc", 80, 20, 8, 3, 50),
        monster("Skeleton", 100, 25, 10, 4, 75),
    ]
    return random.choice(monsters)

def generate_item():
    items = [
        potion("Health Potion", 30),
        potion("Large Health Potion", 50),
        attack_boost("Attack Boost", 10),
        defense_boost("Defense Boost", 5),
    ]
    return random.choice(items)

def generate_weapon():
    weapons = [
        weapon("Sword", 15),
        weapon("Axe", 25),
        weapon("Legendary Sword", 40),
    ]
    return random.choice(weapons)

def random_event(player, place):

    if isinstance(place, BossLair):
        print("You found the final boss!")

        final_boss = boss("Dragon", 300, 40, 25, 10, 500)
        result = combat(player, final_boss)

        if result == "victory":
            return "win"
        elif result == "defeat":
            return "defeat"
        else:
            return "escape"

    if not place.random_events:
        return "continue"

    event = random.randint(1, 100)

    if event <= 40:
        enemy = generate_monster()
        print("You encountered a", enemy.name)
        return combat(player, enemy)

    elif event <= 70:
        found_item = generate_item()
        print("You found:", found_item.name)
        player.add_item(found_item)

    elif event <= 90:
        found_weapon = generate_weapon()
        print("You found:", found_weapon.name)
        player.add_weapon(found_weapon)
        if found_weapon.damage > player.equipped_weapon.damage:
            player.equip_weapon(len(player.weapons) - 1)

    else:
        print("Nothing happens. Keep exploring!")

    return "continue"

# menu
def newgame():
    print("enter your name")
    playername = input("> ").strip() or "Bob"
    hero = player(playername, 100, 20, 10, 1)
    print("You wake up in the middle of a forest with a bag containing only a knife.")
    print("Gain XP, find new weapons and beat the boss to escape the forest.")
    print("Commands: go north / east / south / west, stats, inventory, quit\n")

    result = Map().explore(hero)

    if result == "win":
        print("\nCONGRATULATIONS! You defeated the boss and escaped the forest!")
    elif result == "defeat":
        print("\nGAME OVER. You died in the forest...")
    else:
        print("\nBack to the main menu.")
    time.sleep(1)

def loadgame():
    print("coming version!")

def About():
    print("coming version!")

def quitGame():
    print("Goodbye!")
    raise SystemExit

def mainMenu():
    while True:
        print("\nMAIN MENU :")
        print("1. Create New Game")
        print("2. Load Saved Game")
        print("3. About")
        print("4. Exit\n")

        try:
            choice = int(input("> "))
        except ValueError:
            print("invalid choice !!!!!!!!!!!!!!\n")
            time.sleep(2)
            continue
        except (EOFError, KeyboardInterrupt):
            print()
            raise SystemExit

        if choice == 1:
            newgame()
        elif choice == 2:
            loadgame()
        elif choice == 3:
            About()
        elif choice == 4:
            quitGame()
        else:
            print("invalid choice !!!!!!!!!!!!!!\n")

if __name__ == "__main__":
    mainMenu()
