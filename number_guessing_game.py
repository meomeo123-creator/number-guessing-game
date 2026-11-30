"""A terminal number guessing game. Run with Python 3 (no packages needed)."""

import json
import random
import time
from pathlib import Path


DIFFICULTIES = {"1": ("Easy", 10), "2": ("Medium", 5), "3": ("Hard", 3)}
SCORE_FILE = Path.home() / ".number_guessing_scores.json"


def load_scores():
    """Load the best number of attempts for each difficulty."""
    try:
        data = json.loads(SCORE_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    if not isinstance(data, dict):
        return {}
    return {name: data[name] for name, limit in DIFFICULTIES.values()
            if type(data.get(name)) is int and 1 <= data[name] <= limit}


def save_scores(scores):
    try:
        SCORE_FILE.write_text(json.dumps(scores, indent=2), encoding="utf-8")
    except OSError:
        print("Scores could not be saved, but will be kept for this session.")


def choose_difficulty():
    print("\nPlease select the difficulty level:")
    for key, (name, chances) in DIFFICULTIES.items():
        print(f"{key}. {name} ({chances} chances)")
    while True:
        choice = input("Enter your choice: ").strip().lower()
        for key, (name, chances) in DIFFICULTIES.items():
            if choice in (key, name.lower()):
                return name, chances
        print("Please choose Easy, Medium, or Hard (1, 2, or 3).")


def play_round(scores):
    secret = random.randint(1, 100)
    difficulty, chances = choose_difficulty()
    print(f"\nGreat! You have selected the {difficulty} difficulty level.")
    print(f"You have {chances} chances. Let's start the game!")
    print("Type 'hint' for one free clue during this round.")
    attempts = 0
    hint_used = False
    start = time.monotonic()

    while attempts < chances:
        answer = input("\nEnter your guess: ").strip().lower()
        if answer == "hint":
            if hint_used:
                print("You have already used your hint this round.")
            else:
                parity = "even" if secret % 2 == 0 else "odd"
                lower = ((secret - 1) // 10) * 10 + 1
                print(f"Hint: The number is {parity} and between {lower} and {lower + 9}.")
                hint_used = True
            continue
        try:
            guess = int(answer)
        except ValueError:
            print("Please enter a whole number from 1 to 100, or 'hint'.")
            continue
        if not 1 <= guess <= 100:
            print("Your guess must be between 1 and 100.")
            continue

        attempts += 1
        if guess == secret:
            noun = "attempt" if attempts == 1 else "attempts"
            print(f"Congratulations! You guessed the correct number in {attempts} {noun}.")
            if attempts < scores.get(difficulty, float("inf")):
                scores[difficulty] = attempts
                save_scores(scores)
                print(f"New {difficulty} high score: {attempts} {noun}!")
            break
        direction = "less" if secret < guess else "greater"
        print(f"Incorrect! The number is {direction} than {guess}.")
        print(f"Chances remaining: {chances - attempts}")
    else:
        print(f"Game over! The correct number was {secret}.")

    print(f"Time taken: {time.monotonic() - start:.2f} seconds.")


def show_scores(scores):
    print("\nHigh scores (fewest attempts):")
    for name, _ in DIFFICULTIES.values():
        print(f"  {name}: {scores.get(name, 'No wins yet')}")


def play_again():
    while True:
        answer = input("\nWould you like to play again? (y/n): ").strip().lower()
        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no"):
            return False
        print("Please enter y or n.")


def main():
    print("Welcome to the Number Guessing Game!")
    print("I'm thinking of a number between 1 and 100 each round.")
    print("Choose a difficulty to set your chances. I'll tell you if your guess is too high or too low.")
    print("Invalid guesses and your one hint do not cost a chance.")
    scores = load_scores()
    show_scores(scores)
    try:
        while True:
            play_round(scores)
            show_scores(scores)
            if not play_again():
                break
    except (EOFError, KeyboardInterrupt):
        print()
    print("Thanks for playing!")


if __name__ == "__main__":
    main()
