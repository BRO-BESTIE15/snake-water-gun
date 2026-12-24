from datetime import datetime

import engine
import swg_json


# ANSI colour codes
class Colour:
    GREEN = "\033[92m"  # win
    RED = "\033[91m"  # lose
    YELLOW = "\033[93m"  # draw
    RESET = "\033[0m"
    CYAN = "\033[96m"


RESULT_MAP = {
    "W": f"{Colour.GREEN}You win{Colour.RESET}",
    "L": f"{Colour.RED}You lose{Colour.RESET}",
    "D": f"{Colour.YELLOW}It's a draw{Colour.RESET}",
}


def get_max_rounds():
    """Ask how many rounds to play and validate the answer."""
    while True:
        try:
            max_rounds = int(input("How many rounds would you like to play? "))
            if max_rounds <= 0:
                raise ValueError
            return max_rounds
        except ValueError:
            print("INVALID INPUT!")


def get_input(expected, prompt=""):
    while True:
        try:
            user_input = int(input(prompt))
            if user_input not in expected:
                raise ValueError
            return user_input
        except ValueError:
            print("INVALID INPUT!")


def get_result_msg(result):
    """Return the display message for a round result."""
    return RESULT_MAP[result]


def get_player_move():
    while True:
        try:
            print(
                f" {Colour.CYAN}\tChoose your move:{Colour.RESET}\n"
                " \t0 → 🐍 Snake\n \t1 → 💧 Water\n \t2 → 🔫 Gun"
            )

            player_move = int(input("Your choice: "))

            if player_move not in engine.MOVES:
                raise ValueError

            return player_move

        except ValueError:
            print(f"{Colour.RED}❌ Please enter 0, 1, or 2.{Colour.RESET}")


def final_score(player_score, computer_score, draws):
    """Format the final round scores."""
    return (
        f"{Colour.CYAN}Player: {player_score}{Colour.RESET} \n"
        f"{Colour.RED}Computer: {computer_score}{Colour.RESET} \n"
        f"{Colour.YELLOW}Draws: {draws}{Colour.RESET}"
    )


def main_menu():
    print(
        "\t1. Play Game\n\t2. Statistics\n\t3. Reset Statistics\n\t4. Exit\n"
    )
    return get_input((1, 2, 3, 4), "INPUT: ")


def stats_reset():
    swg_json.default_json()
    print(f"\n{Colour.CYAN}Stats Cleared!   {Colour.RESET}")


def show_title():
    print(f"\n{Colour.CYAN} || 🐍 SNAKE 💧 WATER 🔫 GUN ||   {Colour.RESET}")


def separator():
    print(f"{Colour.CYAN}{'═' * 35}{Colour.RESET}")


def display_final_result(result):
    if result == "D":
        return f"FINAL RESULT: \n{Colour.YELLOW}ITS A DRAW{Colour.RESET}"
    elif result == "W":
        return f"FINAL RESULT: \n{Colour.GREEN}YOU WIN{Colour.RESET}"
    elif result == "L":
        return f"FINAL RESULT: \n{Colour.RED}YOU LOSE{Colour.RESET}"


def game():
    """Run one game and return its round totals."""
    player_score = 0
    computer_score = 0
    draws = 0
    rounds = 0
    max_rounds = get_max_rounds()
    while rounds < max_rounds:
        print(f"\n{Colour.CYAN}══════════ ROUND {rounds + 1} ══════════{Colour.RESET}")
        player_move = get_player_move()
        computer_move = engine.get_computer_move()
        separator()

        print(
            f"Your move is {engine.MOVE_MAP[player_move]}\n"
            f"Computer move is {engine.MOVE_MAP[computer_move]}"
        )
        result = engine.get_result(player_move, computer_move)
        print(get_result_msg(result))
        player_score, computer_score, draws = engine.update_score(
            player_score, computer_score, draws, result
        )
        print(
            f"\nScore → You: {player_score} | "
            f"Computer: {computer_score} | "
            f"Draws: {draws}"
        )
        rounds += 1
        separator()

    # End of loop
    round_win_percentage = engine.calculate_round_win_percentage(
        player_score, max_rounds
    )
    score_final = final_score(player_score, computer_score, draws)
    result_final = engine.final_result(player_score, computer_score)
    print(f"Round win % :{Colour.CYAN} {round_win_percentage:.2f} {Colour.RESET}")
    print(score_final)
    separator()
    print(display_final_result(result_final))

    match_stats = {
        "timestamp": datetime.now().isoformat(),
        "rounds_requested": max_rounds,
        "rounds_won": player_score,
        "rounds_lost": computer_score,
        "rounds_draw": draws,
        "result": result_final,
    }

    return match_stats, result_final


def get_again():
    while True:
        try:
            again = input("Another game? (y/n)").strip().lower()
            if again not in ("y", "n"):
                raise ValueError
            return again
        except ValueError:
            print("INVALID INPUT!")


def record_match(match_stats, result):
    separator()
    print("Saving Stats...")
    swg_json.save_update_stats(match_stats, result)
    print("Stats saved ✅ ")


def show_stats():
    data = swg_json.load_stats()
    last_game = data["last_game"]

    separator()
    print("STATISTICS")
    separator()

    print(f"\nGames Played: {data['games_played']}")
    print(f"\tWon: {data['games_won']}")
    print(f"\tLost: {data['games_lost']}")
    print(f"\tTied: {data['games_tied']}")

    timestamp = last_game["timestamp"]

    if timestamp:
        timestamp = datetime.fromisoformat(timestamp)
        timestamp = timestamp.strftime("%d %b %Y, %I:%M:%S %p")
    result = last_game["result"]

    print(f"\nLast Game: {timestamp or 'N/A'}")
    print(f"\tResult: {RESULT_MAP.get(result, 'N/A')}")

    separator()


def main():
    show_title()

    while True:
        menu_select = main_menu()

        match menu_select:
            case 1:
                while True:
                    match_stats, result = game()
                    record_match(match_stats, result)

                    again = get_again()
                    if again != "y":
                        break

            case 2:
                show_stats()

            case 3:
                stats_reset()

            case 4:
                print("Thanks for playing!")
                return

if __name__ == "__main__":
    main()
