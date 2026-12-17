import math
import random
import re
from pathlib import Path
import matplotlib.pyplot as plt

ALPHABET = "abcdefghijklmnopqrstuvwxyz"
ENGLISH_ORDER = "etaoinsrhdlucmfywgpbvkxqjz"

# These paths are of my local repo

BOOKS_DIR = Path("/run/media/saharsha/New Volume1/IITB/Projects/WiDS: Really Random?/really-random-wids/week1/books")
CIPHERS_DIR = Path("/run/media/saharsha/New Volume1/IITB/Projects/WiDS: Really Random?/really-random-wids/week1/ciphers")

# START OF HELPER FUNCTIONS

    
def clean_text(text):
    # Turns the text into lowercase, strips special characters and spaces
    text = text.lower()
    return re.sub(r"[^a-z]", "", text)

def random_key():
    # Returns a uniformly random permutation of the alphabet as a string
    letters = list(ALPHABET)
    random.shuffle(letters)
    return "".join(letters)

def encrypt(plaintext, key):
    # Encrypts plaintext using the key
    table = str.maketrans(ALPHABET, key)
    return plaintext.translate(table)

def swap_two(key):
    # Returns a copy of the key with two positions randomly swapped.
    i, j = random.sample(range(26), 2)
    k = list(key)
    k[i], k[j] = k[j], k[i]
    return "".join(k)

# END OF HELPER FUNCTIONS 



# 1.1 -- building n-gram tables

def build_ngram_table(books_dir, n):

    table = {}

    for book in Path(books_dir).glob("*.txt"):

        text = clean_text(book.read_text(encoding="utf-8"))

        for i in range(len(text)-n+1):

            gram = text[i:i+n]
            if gram in table:
                table[gram] += 1
            else:
                table[gram] = 1

    return table


def show_top(table, k=20):
    # Prints the most common n-grams, you can use this to test build_ngram_table.
    total = sum(table.values())
    # Sorts (n-gram, count) pairs by count, biggest first.
    pairs = sorted(table.items(), key=lambda pair: pair[1], reverse=True)
    for gram, count in pairs[:k]:
        print(f"{gram!r:8} {count:>9}  {count / total:.4%}")



# 1.2 -- scoring

def make_logprobs(table, floor_factor=0.01):

    total = sum(table.values())

    logprobs = {}

    for gram in table:
        prob = table[gram]/total
        logprobs[gram] = math.log(prob)
    
    floor = math.log(floor_factor/total)

    return logprobs, floor


def score(M, logprobs, floor, n=4):

    reqScore = 0

    for i in range(len(M)-n+1):
        gram = M[i:i+n]

        if gram in logprobs:
            reqScore += logprobs[gram]
        else:
            reqScore += floor

    return reqScore




# 1.3 -- frequency analysis, decryption and hill climbing

def frequency_key(ciphertext):

    frequency = {}

    for letter in ALPHABET:
        frequency[letter] = ciphertext.count(letter)

    sorted_letters = sorted(ALPHABET, key=lambda letter: frequency[letter], reverse=True)

    key = {}

    for i in range(26):
        key[ENGLISH_ORDER[i]] = sorted_letters[i]

    result = ""

    for letter in ALPHABET:
        result += key[letter]

    return result



def decrypt(ciphertext, key):

    table = str.maketrans(key, ALPHABET)

    return ciphertext.translate(table)


def hill_climb(ciphertext, logprobs, floor, start_key=None, max_fails=1000, print_every=40):

    if start_key is None:
        key = frequency_key(ciphertext)
    else:
        key = start_key

    message = decrypt(ciphertext, key)
    best_score = score(message, logprobs, floor)

    history = []
    fails_count = 0
    iteration = 0

    while fails_count < max_fails:

        new_key = swap_two(key)

        new_message = decrypt(ciphertext, new_key)
        new_score = score(new_message, logprobs, floor)

        iteration += 1

        if new_score > best_score:
            key = new_key
            best_score = new_score
            fails_count = 0

        else:
            fails_count += 1

        history.append(best_score)

    return key, best_score, history


def plot_history(history, title="Hill climbing"):
    # Plot history which is returned from hill_climb.
    plt.plot(history)
    plt.xlabel("Iteration")
    plt.ylabel("Score S(M)")
    plt.title(title)
    plt.show()



# 1.4 -- hill climbing with random restarts

def hill_climb_with_restarts(ciphertext, logprobs, floor, n_restarts=20, **kwargs):

    initial_key = frequency_key(ciphertext)

    best_key = None
    best_score = float("-inf") 
    
    #could've initialised the above score using the first modified key as the best score instead of negative infinity,
    # but was lazy enough and ended up writing this whole comment instead 
    
    for i in range(n_restarts):

        start_key = initial_key

        for j in range(5):
            start_key = swap_two(start_key)

        new_key, new_score, history = hill_climb(ciphertext, logprobs, floor, start_key=start_key, **kwargs)

        if new_score > best_score:
            best_score = new_score
            best_key = new_key

    return best_key


# 1.5 -- allowing downhill movement

def estimate_T0(ciphertext, logprobs, floor, n_samples=300):

    key = frequency_key(ciphertext)

    bad_moves_count = 0
    bad_moves_sum = 0

    for i in range(n_samples):

        new_key = swap_two(key)

        message = decrypt(ciphertext, key)
        new_message = decrypt(ciphertext, new_key)

        score_1 = score(message, logprobs, floor)
        score_2 = score(new_message, logprobs, floor)

        if score_2 < score_1:
            bad_moves_sum += score_1 - score_2
            bad_moves_count += 1
        else:
            key = new_key
    if bad_moves_count != 0:
        T0 = bad_moves_sum / bad_moves_count
    else:
        T0 = 1.0

    return T0
    

def anneal(ciphertext, logprobs, floor, T0, start_key=None, alpha=0.995, steps_per_T=20, T_min_frac=0.01):

    if start_key is None:
        key = frequency_key(ciphertext)
    else:
        key = start_key

    message = decrypt(ciphertext, key)
    score_1 = score(message, logprobs, floor)

    best_key = key
    best_score = score_1

    T = T0

    while T>T_min_frac * T0:

        for i in range(steps_per_T):
            
            new_key = swap_two(key)
            new_message = decrypt(ciphertext, new_key)
            score_2 = score(new_message, logprobs, floor)
            
            difference = score_2 - score_1

            if score_2 > best_score:
                best_score = score_2
                best_key = new_key

            if difference > 0 or random.random() < math.exp(difference / T):
                key = new_key
                score_1 = score_2

        T *= alpha

    return best_key
            

def anneal_with_restarts(ciphertext, logprobs, floor, T0, n_restarts=3, **kwargs):
   
    initial_key = frequency_key(ciphertext)

    best_key = None
    best_score = float("-inf")

    for i in range(n_restarts):
        
        key = initial_key

        for j in range(5):
            key = swap_two(key)

        new_key = anneal(ciphertext, logprobs, floor, T0, start_key=key, **kwargs)

        message = decrypt(ciphertext, new_key)
        new_score = score(message, logprobs, floor)

        if new_score > best_score:
            best_score = new_score
            best_key = new_key

    return best_key



# 1.6 -- comparison

def accuracy(decrypted_message, original_message):

    matched_characters_count = 0

    for i in range(len(original_message)):
        if decrypted_message[i] == original_message[i]:
            matched_characters_count += 1

    return matched_characters_count / len(original_message) * 100

def compare_methods(plaintext, logprobs, floor, lengths=(100, 200, 500), n_trials=20):
    
    # TODO: For each ciphertext length, run n_trials random keys through:(a) hill climbing, (b) with restarts, 
    # (c) with downhill moves, (d) downhill moves AND restarts. Report how often each recovers the exact plaintext, 
    # and how long it takes. Then, make the writeup.

    total_1 = 0
    total_2 = 0
    total_3 = 0
    total_4 = 0
    
    for i in range(n_trials):

        key = random_key()
        ciphertext = encrypt(plaintext, key)

        T0 = estimate_T0(ciphertext, logprobs, floor)

        key_1, a, b = hill_climb(ciphertext, logprobs, floor)
        key_2 = hill_climb_with_restarts(ciphertext, logprobs, floor)
        key_3 = anneal(ciphertext, logprobs, floor, T0)
        key_4 = anneal_with_restarts(ciphertext, logprobs, floor, T0)

        decrypted_1 = decrypt(ciphertext, key_1)
        decrypted_2 = decrypt(ciphertext, key_2)
        decrypted_3 = decrypt(ciphertext, key_3)
        decrypted_4 = decrypt(ciphertext, key_4)

        total_1 += accuracy(decrypted_1, plaintext)
        total_2 += accuracy(decrypted_2, plaintext)
        total_3 += accuracy(decrypted_3, plaintext)
        total_4 += accuracy(decrypted_4, plaintext)

    print(total_1 / n_trials, total_2 / n_trials, total_3 / n_trials, total_4 / n_trials)


# 1.7 -- challenge

def crack_all(ciphers_dir, logprobs, floor):

    for cipher_file in Path(ciphers_dir).glob("*.txt"):

        ciphertext = clean_text(cipher_file.read_text(encoding="utf-8"))

        best_score = float("-inf")
        best_key = None
        best_message = None

        for i in range(5):

            T0 = estimate_T0(ciphertext, logprobs, floor)

            key = anneal_with_restarts(ciphertext, logprobs, floor, T0)

            message = decrypt(ciphertext, key)

            new_score = score(message, logprobs, floor)

            if new_score > best_score:
                best_score = new_score
                best_key = key
                best_message = message

        print("Best key: ", best_key)
        print("Decrypted message: ", best_message)




table = build_ngram_table(BOOKS_DIR, 4)

logprobs, floor = make_logprobs(table)

crack_all(CIPHERS_DIR, logprobs, floor)