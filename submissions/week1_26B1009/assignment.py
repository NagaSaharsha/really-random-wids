import math
import random
import re
from pathlib import Path
import matplotlib.pyplot as plt

ALPHABET = "abcdefghijklmnopqrstuvwxyz"
ENGLISH_ORDER = "etaoinsrhdlucmfywgpbvkxqjz"

# Change the paths below as needed when you do this on your local.

BOOKS_DIR = Path("/run/media/saharsha/New Volume/IITB/Projects/WiDS: Really Random?/really-random-wids/week1/books")
CIPHERS_DIR = Path("/run/media/saharsha/New Volume/IITB/Projects/WiDS: Really Random?/really-random-wids/week1/ciphers")

# START OF HELPER FUNCTIONS (no need to edit)

    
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

 
    # TODO: Implement the plain hill-climbing algorithm. 
    # 1. Start from start_key (by default, frequency_key(ciphertext)); compute S(M) for its decryption.
    # 2. Propose k' = swap_two(k). If S(M') > S(M), accept it.
    # 3. Stop after max_fails consecutive failed swaps.
    # 4. Every print_every iterations, print the current best decryption.
    # 5. Record the score at each iteration so you can plot it.
    # Return (best_key, best_score, history) where history is a list of scores.


def plot_history(history, title="Hill climbing"):
    # Plot history which is returned from hill_climb.
    plt.plot(history)
    plt.xlabel("Iteration")
    plt.ylabel("Score S(M)")
    plt.title(title)
    plt.show()



# 1.4 -- hill climbing with random restarts

def hill_climb_with_restarts(ciphertext, logprobs, floor, n_restarts=20, **kwargs):

    # TODO: Run hill-climbing n_restarts times and return the best KEY found. Since using frequency_key every time
    # would be deterministic, instead decide some way to make the initial key different every time (some ideas: you can shake up the
    # initial key a little by doing a few random swaps or something similar; or you can even start with a completely random key 
    # every time. You can compare multiple ideas and write about them in your writeup). 
    
    raise NotImplementedError



# 1.5 -- allowing downhill movement

def estimate_T0(ciphertext, logprobs, floor, n_samples=300):

    # TODO: Estimate the initial value of the temperature T0 by running the algorithm in notes, i.e. finding the average "value"
    # of a bad move. When doing this, do NOT allow downhill movement (so run the normal hill-climbing algorithm).
    
    raise NotImplementedError

def anneal(ciphertext, logprobs, floor, T0, start_key=None, alpha=0.995, steps_per_T=20, T_min_frac=0.01):

    # TODO: Implement hill-climbing with downhill motion.
    # 1. If S(M') < S(M), accept with probability exp((S(M') - S(M)) / T). Hint: random.random() 
    # returns a uniform number in [0, 1).
    # 2. Every `steps_per_T` steps, set T = alpha * T.
    # 3. Stop when T < T_min_frac * T0.
    # 4. Keep track of the best KEY seen so far, and return that one.

    raise NotImplementedError

def anneal_with_restarts(ciphertext, logprobs, floor, T0, n_restarts=3, **kwargs):
   
    # TODO: Combine the ideas of annealing/downhill with random restarts. Again, return the best KEY found.

    raise NotImplementedError



# 1.6 -- comparison

def compare_methods(plaintext, logprobs, floor, lengths=(100, 200, 500), n_trials=20):
    
    # TODO: For each ciphertext length, run n_trials random keys through:(a) hill climbing, (b) with restarts, 
    # (c) with downhill moves, (d) downhill moves AND restarts. Report how often each recovers the exact plaintext, 
    # and how long it takes. Then, make the writeup.
 
    raise NotImplementedError



# 1.7 -- challenge

def crack_all(ciphers_dir, logprobs, floor):

    # TODO: Break every cipher in ciphers_dir and print each recovered message. Use your best algorithm. Even after doing 
    # so, you may need to do some switching, etc. manually.
    # Then DM them to me!!
 
    raise NotImplementedError







# Use the following as a quick-start sanity check.

if __name__ == "__main__":
    random.seed(0)
 
    # 1.1
    quad = build_ngram_table(BOOKS_DIR, 4)
    show_top(quad, 20)
 
    # 1.2
    logprobs, floor = make_logprobs(quad)
    real = "itisatruthuniversallyacknowledgedthatasinglemaninpossessionofagoodfortune" # short text, so result may not be exact!
    shuffled = "".join(random.sample(real, len(real)))
    print("real:", score(real, logprobs, floor))
    print("shuffled:", score(shuffled, logprobs, floor))
 
    # 1.3 (hill_climb starts from frequency_key by default)
    key = random_key()
    cipher = encrypt(real, key)
    assert decrypt(cipher, key) == real, "decrypt should invert encrypt"
    best_key, best_score, history = hill_climb(cipher, logprobs, floor)
    print(decrypt(cipher, best_key))
    plot_history(history)