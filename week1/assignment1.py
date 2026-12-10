import math
import random
import re
from pathlib import Path
import matplotlib.pyplot as plt

ALPHABET = "abcdefghijklmnopqrstuvwxyz"
BOOKS_DIR = Path("./books")
CIPHERS_DIR = Path("./ciphers")

# START OF HELPER FUNCTIONS (no need to edit)

def clean_text(text):
    # Turns the text into lowercase, turns special characters into spaces, collapses repeated spaces
    text = text.lower()
    text = re.sub(r"[^a-z]+", " ", text)
    return text.strip()

def random_key():
    # Returns a uniformly random permutation of the alphabet as a string
    letters = list(ALPHABET)
    random.shuffle(letters)
    return "".join(letters)

def encrypt(plaintext, key):
    # Encrypts plaintext using the key
    table = str.maketrans(ALPHABET, key)
    return plaintext.translate(table)

# END OF HELPER FUNCTIONS 



# 1.1 -- building n-gram tables

def build_ngram_table(books_dir, n):

    # TODO: read the books in books_dir, clean_text on each one, then slide a window across the text of each book and record
    # the counts of n-grams in each one. Return a dictionary mapping n-gram strings to their counts. Remember to INCLUDE spaces 
    # in n-grams! But don't cross book boundaries.
    
    raise NotImplementedError

def show_top(table, k=20):
    # Prints the most common n-grams, you can use this to test build_ngram_table.
    total = sum(table.values())
    # Sorts (n-gram, count) pairs by count, biggest first.
    pairs = sorted(table.items(), key=lambda pair: pair[1], reverse=True)
    for gram, count in pairs[:k]:
        print(f"{gram!r:8} {count:>9}  {count / total:.4%}")



# 1.2 -- scoring

def make_logprobs(table, floor_factor=0.01):

    # TODO: Use the n-gram table to make a new dictionary of log-probability scores. Also return a floor value for n-grams
    # that never appear, e.g. log(floor_factor/total). This function should return (logprobs_dict, floor_value).

    raise NotImplementedError
 
 
def score(M, logprobs, floor, n=4):

    # TODO: Implement the score for a string M. If it is higher, then it can be interpreted as "more English-like". Unseen n-grams
    # get "floor". After implementing, check that real English strings score much higher than random strings.

    raise NotImplementedError



# 1.3 -- frequency analysis, decryption and hill climbing

def frequency_key(ciphertext):
    