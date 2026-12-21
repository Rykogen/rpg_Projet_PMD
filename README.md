# The Forest - RPG

Petit RPG tour par tour écrit en Python. Le joueur explore une forêt, ramasse des objets et des armes, gagne de l'XP en combattant des monstres, puis affronte le dragon pour s'échapper.

Le projet existe en deux versions :

- `rpg_game.py` : la version terminal, avec `print` et `input`
- `rpg_gui.py` : la version graphique avec pygame, où tous les graphismes sont dessinés en code

Les deux versions utilisent **la même logique** : `rpg_gui.py` importe `rpg_game.py` au lieu de réécrire les personnages, les dégâts ou la carte. Quand la logique affiche du texte, l'interface le capture et l'ajoute au journal à l'écran.

## Contexte du projet

Le dépôt est un travail de groupe. Certains fichiers ont été faits séparément puis assemblés :

- `Place.py` contient les briques de la carte : les lieux, les directions et la classe `Map`. C'est à partir de ce fichier que la partie exploration de `rpg_game.py` a été construite.
- `main_menu.py` contient le premier menu terminal. Il a servi de base aux fonctions `mainMenu`, `newgame`, `loadgame`, `About` et `quitGame` de `rpg_game.py`.
- Les autres fonctions de `rpg_game.py` (personnages, combat, objets, évènements aléatoires) n'ont pas de fichier dédié ici : elles ont été écrites par mon partenaire et se trouvent sur sa branche du projet.
- `rpg_gui.py` est l'interface graphique qui vient se brancher par-dessus l'ensemble.

Ce README explique le jeu dans son état assemblé.

## Lancer le jeu

```bash
pip install pygame
python rpg_gui.py
```

Version terminal :

```bash
python rpg_game.py
```

Les briques seules :

```bash
python Place.py
python main_menu.py
```

`pygame` n'est nécessaire que pour `rpg_gui.py`.

## description du jeu

Tu te réveilles au milieu d'une forêt avec un couteau pour seule arme. La carte est un petit grillage de onze lieux : le point de départ, les bois, une clairière, une rivière, des grottes, un marais, un étang, et l'antre du roi au nord.

À chaque déplacement, un évènement peut arriver dans les lieux normaux :

| tirage (1 à 100) | évènement |
| --- | --- |
| 1 - 40 | un monstre apparaît et le combat commence |
| 41 - 70 | un objet est ramassé (potion ou boost) |
| 71 - 90 | une arme est trouvée et équipée si elle est plus forte |
| 91 - 100 | rien ne se passe |

Les deux lieux spéciaux (`Start` et `BossLair`) ne déclenchent jamais d'évènement aléatoire. L'antre lance directement le combat contre le dragon (300 PV, 40 d'attaque, 25 de défense). Le but est de le battre pour finir le jeu. Si le joueur meurt, c'est la fin aussi.

![Menu principal](screens/menu.png)

## Commandes

Version graphique :

- exploration : `Z Q S D`, flèches du clavier, ou boutons N / W / S / E
- combat : clic sur les boutons, `Entrée` ou `Espace` pour continuer
- objets : clic dans le panneau latéral pour équiper une arme
- `Échap` : retour au menu

Version terminal :

- `go north`, `go south`, `go east`, `go west` (ou `n`, `s`, `e`, `w`, `z`, `q`, `d`)
- `stats`, `inventory` / `inv` / `i`, `quit` / `menu`

## architecture des fichiers

| fichier | rôle |
| --- | --- |
| `Place.py` | brique de base : lieux, directions, classe `Map`, boucle d'exploration simple |
| `main_menu.py` | brique de base : premier menu terminal en `match` |
| `rpg_game.py` | jeu complet en terminal : personnages, objets, carte, combat, évènements, menu |
| `rpg_gui.py` | interface pygame : scènes dessinées, personnages, HUD, gestion des entrées |
| `screens/` | captures du jeu et du code dans VS Code, utilisées dans ce README |

## Les briques : Place.py et main_menu.py

### Place.py

Le fichier définit un dictionnaire `DIRECTIONS` qui associe chaque commande à un décalage `(dx, dy)`. Par exemple `"north": (0, 1)` et `"z": (0, 1)` : plusieurs langages et raccourcis pointent vers la même direction.

La classe `Place` est la base de tous les lieux. Elle porte trois informations : `x`, `y` et `description`. Son attribut de classe `random_events = True` indique qu'un évènement peut arriver quand on arrive dessus. `describe()` attend une demi-seconde puis affiche la description.

Chaque lieu est une sous-classe qui ne fait qu'appeler `super().__init__()` avec ses coordonnées et sa description :

```python
class Clearing(Place):
    def __init__(self):
        super().__init__(0, 1, "A clearing covered in ferns.")
```

Deux lieux se détachent :

- `Start` (0, 0) : `random_events = False`, le joueur commence là sans combat.
- `BossLair` (0, 3) : `random_events = False` aussi, et `describe()` coupe la description en phrases avec une pause d'une seconde et demie entre chaque, pour le côté dramatique.

`Map` contient la liste des onze lieux. `get_place(x, y)` cherche celui qui correspond aux coordonnées, `exists(x, y)` vérifie qu'il existe, et `move(place, command)` calcule la nouvelle position. Si le lieu n'existe pas, `move` renvoie `None` et le joueur reste bloqué par les arbres.

`explore()` est la première boucle de jeu : elle affiche le lieu, lit une commande, gère `quit` / `menu`, déplace le joueur, et s'arrête quand il atteint l'antre du boss. C'est cette version simple qui a ensuite été reprise dans `rpg_game.py` avec le héros et les évènements aléatoires en plus.

![Fonction move de Place dans VS Code](screens/code_Place.png)

### main_menu.py

Ce fichier montre le premier menu : une boucle `while True` avec quatre choix, gérés par un `match`. La saisie est convertie avec `int(input())` et une erreur de conversion affiche un message puis relance la boucle. `KeyboardInterrupt` et `EOFError` quittent proprement le programme.

`newgame()` demande un nom, affiche le message de réveil, puis lance `Place.Map().explore()`. Les fonctions `loadgame()` et `About()` affichent `coming version!`, et `quitGame()` lève `SystemExit`.

Cette structure est reprise à l'identique (ou presque) dans les fonctions `mainMenu`, `newgame`, `loadgame`, `About` et `quitGame` de `rpg_game.py`.

![Code du menu dans VS Code](screens/code_menu.png)

## rpg_game.py : la logique

Tout est dans un seul fichier pour que la version terminal puisse tourner sans dépendance. Les classes et fonctions sont regroupées par blocs repérés par des commentaires simples : `# characters`, `# items`, `# map`, `# combat`, `# events`, `# menu`.

### personnages

`Character` est la classe mère. Elle stocke `name`, `hp`, `max_hp`, `attack`, `defense` et `level`.

- `display_stats()` affiche ces valeurs.
- `attack_target(target)` calcule `max(1, self.attack - target.defense)`, retire les PV à la cible (avec un plancher à zéro) et affiche un petit compte rendu.
- `is_alive()` renvoie `hp > 0`.

`player` hérite de `Character` et ajoute ce qui est propre au héros :

- `xp`, `xp_required` (= `100 * level`), `inventory`, `weapons` (une liste qui contient au départ `"Knife"` avec 5 dégâts) et `equipped_weapon`.
- `display_stats()` affiche les stats de base puis l'XP, l'inventaire, les armes et l'arme équipée.
- `add_item(item)` ajoute un objet à l'inventaire.
- `show_inventory()` affiche les objets numérotés à partir de 1, ou `Inventory is empty`.
- `use_item(index)` utilise l'objet à l'index donné, le retire de la liste et renvoie `True` / `False`.
- `attack_target(target)` écrase la version de `Character` : les dégâts sont `max(1, self.attack + equipped_weapon.damage - target.defense)`, donc l'arme compte.
- `add_weapon(weapon)` ajoute une arme à la liste.
- `equip_weapon(index)` change l'arme équipée.
- `gain_xp(amount)` ajoute de l'XP et appelle `level_up()` dans une boucle tant que le seuil est dépassé.
- `level_up()` passe un niveau, gagne 20 PV max, 5 d'attaque, 3 de défense, remet les PV au maximum et recalcule le seuil d'XP.

```python
def gain_xp(self, amount):
    self.xp += amount
    while self.xp >= self.xp_required:
        self.xp -= self.xp_required
        self.level_up()
```

![Fonction attack_target du joueur dans VS Code](screens/code_player_attack.png)

`monster` hérite de `Character` et ajoute `xp_reward`, la quantité d'XP donnée quand il meurt. `boss` hérite de `monster` : pour l'instant il ne change que le nom de classe, ce qui permet de le repérer avec `isinstance(place, g.boss)` dans l'interface.

### objets et armes

`weapon` porte un `name` et un `damage`, avec `display_stats()`.

`item` porte un `name` et une `value`. Les trois sous-classes définissent `use(player)` :

- `potion` : soigne `value` PV sans dépasser `max_hp`
- `attack_boost` : ajoute `value` à l'attaque
- `defense_boost` : ajoute `value` à la défense

Les boosts d'attaque et de défense ne durent que le temps d'un combat : `combat()` sauvegarde les valeurs initiales et les restaure à la fin.

### carte

`DIRECTIONS`, `Place` et les lieux viennent de la brique `Place.py`. `Map` est reprise aussi, avec une différence : `explore(hero)` reçoit le héros. Elle gère en plus les commandes `stats` et `inventory`, appelle `random_event(hero, current)` à chaque arrivée, et rapporte `"win"`, `"defeat"` ou `"quit"` selon l'issue.

Si le joueur s'enfuit de l'antre du boss, la boucle le renvoie sur la case précédente :

```python
if result == "escape" and isinstance(current, BossLair):
    print("You run back out of the lair...")
    current = previous
    current.describe()
```

### combat

`combat(player, monster)` est une boucle `while` tant que les deux sont en vie. Les choix sont `1` attaquer, `2` utiliser un objet, `3` s'enfuir. Après une action valide du joueur, le monstre contre-attaque s'il est encore vivant, puis il y a une pause d'une seconde.

La fonction renvoie `"escape"`, `"victory"` ou `"defeat"`. En cas de victoire, elle appelle `player.gain_xp(monster.xp_reward)`.

![Fonction combat dans VS Code](screens/code_combat.png)

### évènements aléatoires

`generate_monster()` choisit parmi Goblin, Wolf, Orc et Skeleton. `generate_item()` choisit une potion ou un boost. `generate_weapon()` choisit Sword, Axe ou Legendary Sword.

`random_event(player, place)` décide de ce qui arrive :

- dans l'antre du boss : combat fixe contre le dragon, puis retour `"win"`, `"defeat"` ou `"escape"`
- dans un lieu sans évènement (`random_events = False`) : retour `"continue"`
- sinon : un tirage au sort entre 1 et 100, selon le tableau de probabilités plus haut

Si l'arme trouvée est plus forte que l'arme équipée, elle est équipée automatiquement.

![Fonction random_event dans VS Code](screens/code_events.png)

![Exploration](screens/explore.png)

### menu terminal

`mainMenu()` affiche les quatre choix avec des `if / elif`. `newgame()` demande un nom (par défaut `"Bob"`), crée le héros avec 100 PV, 20 d'attaque, 10 de défense, lance `Map().explore(hero)` et affiche le message de fin selon le résultat.

`loadgame()` et `About()` affichent `coming version!`. `quitGame()` affiche `Goodbye!` puis lève `SystemExit`. Le `if __name__ == "__main__"` appelle `mainMenu()`.

## rpg_gui.py : l'interface

Le fichier importe `rpg_game as g` et n'écrase pas la logique. Il change juste la façon dont on voit le jeu et dont on donne les ordres.

![Combat](screens/combat.png)

### les couleurs et helpers

Les constantes `PANEL`, `EDGE`, `TEXT`, `DIM`, `GREEN`, `RED`, `YELLOW`, `CYAN`, `GOLD`, `BTN` et `BTN_OFF` définissent la palette. `MOVE_KEYS` associe les touches fléchées et ZQSD (plus `w` et `a`) aux directions du moteur. `HERO_POS` et `ENEMY_POS` donnent la position des personnages dans l'arène, et `ENEMY_SCALE` ajuste la taille de chaque monstre.

 Fonctions utilitaires :

- `load_fonts()` crée les polices dans le dictionnaire `FONTS` avec les clés `sm`, `f`, `b`, `big`, `huge`, `title`.
- `lerp(a, b, t)` et `shade(c, f)` mélangent ou assombrissent des couleurs.
- `txt(surf, s, key, color, pos, anchor, alpha)` affiche du texte et renvoie son rectangle.
- `wrap(s, key, width)` coupe une phrase en lignes selon la largeur disponible.
- `panel()`, `bar()` et `hp_color()` dessinent les cadres, les barres de PV / XP et choisissent la couleur de la barre de vie.
- `capture(fn, *args)` exécute une fonction du moteur en redirigeant `stdout` vers un `StringIO`, puis renvoie `(résultat, lignes)`. C'est le pont entre les `print` du moteur et le journal graphique.
- `place_name(place)` transforme `DarkWoods` en `Dark Woods` et donne de vrais noms à `Start` et `BossLair`.
- `group_items()` et `group_weapons()` regroupent les objets et armes identiques pour les afficher avec un compteur.

![Fonction capture dans VS Code](screens/code_capture.png)

### les scènes

`FOREST` et `THEMES` donnent les couleurs du ciel, du sol, des arbres et les effets spéciaux de chaque lieu (`mist`, `cave`, `stream`, `pond`, `flowers`, `lair`...). `render_scene(kind, size)` dessine la scène correspondante avec un `random.Random(kind)` : le décor est donc toujours le même pour un même lieu. `get_scene(kind, size)` met le résultat en cache dans `_scene_cache` pour ne pas redessiner à chaque frame.

Le boss a un ciel rouge, des stalagmites et une lueur orange. Les grottes ont des gouttes d'eau, la rivière des reflets, le marais de la brume.

### les personnages

`shadow()` dessine l'ombre au sol. `draw_hero()` dessine le héros avec des rectangles et des cercles : tunique, ceinture, tête, cheveux, et une arme dont la forme change selon `weapon` (`Knife`, `Sword`, `Axe`, `Legendary Sword`). `draw_enemy()` fait la même chose pour Goblin, Wolf, Orc, Skeleton et Dragon, avec un `else` pour un monstre générique.

### la classe Game

`Game.__init__()` initialise pygame, la fenêtre 1000 x 700, l'horloge, les polices, et toutes les variables d'état :

- `state` : `menu`, `name`, `about`, `explore`, `combat`, `end`
- `hero`, `map`, `place`, `previous`, `visited`
- `enemy`, `saved_stats`, `phase`, `enemy_at`, `is_boss`, `result`
- `log`, `floaters`, `banner`, `hit_until`, `toast`, `click`, `mouse`, `now`

`classify()` choisit la couleur d'une ligne du journal. `add_log()` ajoute une ou plusieurs lignes. `add_combat_log()` fait la même chose pendant un combat en colorant différemment les actions du héros et de l'ennemi. `float()` crée un texte flottant, `hit()` déclenche le secouement et le `-dégâts`.

`new_game(name)` crée le héros et la carte, place le joueur au départ, remplit le journal d'accueil et passe en `explore`. `try_move(command)` appelle `g.Map.move()`, met à jour `visited`, affiche la description, puis déclenche `random_event()`.

`random_event()` reproduit les probabilités du moteur mais avec des effets graphiques : apparition du monstre, texte flottant `+ objet`, bannière de niveau. `take_weapon()` ajoute l'arme et l'équipe si elle est plus forte. Les deux fonctions passent par `capture()` pour récupérer les messages du moteur.

`start_combat(enemy, text)` sauvegarde l'attaque et la défense, prépare le journal et passe en phase `intro`. `combat_attack()` appelle `hero.attack_target()` via `capture()`, affiche les dégâts flottants puis passe à `end_player_turn()`.

![Fonction start_combat dans VS Code](screens/code_start_combat.png)

`end_player_turn()` programme l'attaque ennemie 800 ms plus tard si le monstre est vivant, sinon termine le combat. `enemy_turn()` fait attaquer le monstre et redonne la main au joueur, ou termine en défaite.

`end_combat(result)` restaure les stats, gère la fuite (retour à la case précédente si c'était le boss), la victoire (XP, bannière de level up) ou la défaite. `leave_combat()` renvoie soit en exploration, soit à l'écran de fin.

`on_key(e)` gère le clavier selon l'état : saisie du nom, déplacement, `Entrée` / `Espace` pendant le combat, `Échap` pour revenir au menu. `update()` met à jour l'horloge, supprime les textes flottants trop vieux et déclenche l'attaque ennemie quand le délai est écoulé.

### les widgets et écrans

`button(rect, label, ...)` dessine un bouton avec effet de survol et renvoie `True` s'il a été cliqué. `draw_log()` affiche le journal avec un effet de fondu. `draw_floaters()` animate les textes flottants. `draw_banner()` affiche la bannière de level up. `draw_topbar()` affiche le titre et le bouton Menu. `draw()` efface l'écran, appelle la fonction d'écran correspondant à `state`, puis dessine les flottants et la bannière. `backdrop()` affiche une scène avec un voile semi-transparent.

Les écrans sont :

- `draw_menu()` : titre, Nouvelle partie, Charger (message `Coming version!`), À propos, Quitter
- `draw_name()` : champ de texte pour le nom, avec curseur clignotant et valeur par défaut `Bob`
- `draw_about()` : présentation et liste des contrôles
- `draw_stats()` : nom, niveau, barres de PV et d'XP, attaque, défense, arme équipée
- `draw_minimap()` : grille des lieux visités avec le joueur en doré
- `draw_inventory()` : armes cliquables pour les équiper, puis la liste des objets
- `draw_explore()` : scène, héros animé, boutons de déplacement, journal, stats, mini-carte, inventaire
- `draw_fighter_card()` : carte d'un combattant avec nom, niveau et barre de vie
- `draw_combat()` : arène, personnages qui tremblent quand ils reçoivent un coup, cartes des combattants, journal et panneau d'action dont le contenu dépend de `phase` (`intro`, `player`, `enemy_wait`, `items`, `victory`, `defeat`)

![Fonction draw_combat dans VS Code](screens/code_draw_combat.png)
- `draw_end()` : écran de victoire ou de défaite avec le nom et le niveau du héros

![Game over](screens/game_over.png)

`run()` est la boucle principale : elle vide la file d'évènements, gère la fermeture, les clics et le clavier, appelle `update()`, `draw()`, `flip()` et limite la cadence à 60 FPS via `clock.tick(FPS)`.

## Ce qui reste à faire

- le chargement de sauvegarde (`loadgame`) affiche encore `coming version!` dans les deux versions
- la page À propos du terminal affiche aussi `coming version!`, mais elle est écrite dans `draw_about()` en graphique
- le boss n'a pas encore d'attaque spéciale : il utilise `attack_target()` comme les autres monstres
