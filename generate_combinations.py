import pandas as pd
import itertools

def generate_combinations(n):
    """
    Generate all n-letter combinations from the English alphabet.
    n = 2 -> AA, AB, ..., ZZ
    n = 4 -> AAAA, AAAB, ..., ZZZZ
    """
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    combinations = [''.join(pair) for pair in itertools.product(letters, repeat=n)]
    # column_name = f"{n}_letter_combinations"
    column_name = ''
    if n == 2:
        column_name = 'prefix'
    elif n == 4:
        column_name = 'wlpID'
    return pd.DataFrame(combinations, columns=[column_name])

def generate_integer_combinations(n):
    """
    Generate all n-digit integer combinations (with leading zeros).
    n = 3 -> 000, 001, ..., 999
    """
    digits = "0123456789"
    combinations = [''.join(pair) for pair in itertools.product(digits, repeat=n)]
    # column_name = f"{n}_integer_combinations"
    column_name = 'contraSubAccount'
    return pd.DataFrame(combinations, columns=[column_name])

if __name__ == "__main__":
    # Example: 2-letter combos
    df2 = generate_combinations(2)
    df2.to_csv("resources/two_letter_combinations.csv", index=False)
    print("Saved 2-letter combinations to resources/two_letter_combinations.csv")

    # Example: 3-Integer combos
    df3 = generate_integer_combinations(3)
    df3.to_csv("resources/three_integer_combinations.csv", index=False)
    print("Saved 3-integer combinations to resources/three_integer_combinations.csv")

    # Example: 4-letter combos
    df4 = generate_combinations(4)
    df4.to_csv("resources/four_letter_combinations.csv", index=False)
    print("Saved 4-letter combinations to resources/four_letter_combinations.csv")

