#it's the main menu we can see when the game is launched
import time
import Place
def mainMenu():
    while True:
        print("MAIN MENU   =")
        print("1. new game")
        print("2. load game")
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

        match choice:
            case 1:
                newgame()
            case 2:
                loadgame()
            case 3:
                About()
            case 4:
                quitGame()
            case _:
                print("invalid choice !!!!!!!!!!!!!!\n")
                continue

        break


def newgame():
    print("enter your name")
    playername=input(">")
    print("You wake up!")
    print(Place.Map().explore())
    
def loadgame():
    print("coming version!")
def About():
    print("coming version!")
def quitGame():
    raise SystemExit


mainMenu()
