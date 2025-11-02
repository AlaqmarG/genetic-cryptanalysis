"""
Evaluation module for Vigenere cipher cryptanalysis.

This module provides functions to encrypt, decrypt, and evaluate the fitness of keys
for the Vigenere cipher. The fitness function measures how closely the decrypted text
matches expected English letter frequencies.
"""

import string

def decrypt(k, t):
    """
    Decrypt the ciphertext using the provided key.

    Args:
        k (str): The decryption key, consisting of lowercase letters and '-' for variable length.
        t (str): The ciphertext to decrypt.

    Returns:
        str: The decrypted plaintext.
    """
    # Sanitize the cipher and the key
    cipher = t.lower()
    cipher = ''.join(c for c in cipher if c.isalpha())

    ke = k.lower()
    ke = ''.join(c for c in ke if c.isalpha() or c == '-')

    # Remove '-' from key for effective key
    key_str = ke.replace('-', '')
    key = [ord(c) - ord('a') for c in key_str]

    # Run the decryption
    plain = ""
    key_ptr = 0
    for i in range(len(cipher)):
        key_char = 0
        if len(key) > 0:
            # Ignore any value not in the expected range
            while key_ptr < len(key) and (key[key_ptr] > 25 or key[key_ptr] < 0):
                key_ptr += 1
            if key_ptr < len(key):
                key_char = key[key_ptr]
                key_ptr = (key_ptr + 1) % len(key)
        plain += chr(((ord(cipher[i]) - ord('a') + 26 - key_char) % 26) + ord('a'))
    return plain

def encrypt(k, t):
    """
    Encrypt the plaintext using the provided key.

    Args:
        k (str): The encryption key, consisting of lowercase letters and '-' for variable length.
        t (str): The plaintext to encrypt.

    Returns:
        str: The encrypted ciphertext.
    """
    # Sanitize the plain and the key
    plain = t.lower()
    plain = ''.join(c for c in plain if c.isalpha())

    ke = k.lower()
    ke = ''.join(c for c in ke if c.isalpha() or c == '-')

    # Remove '-' from key for effective key
    key_str = ke.replace('-', '')
    key = [ord(c) - ord('a') for c in key_str]

    # Encrypt the text
    cipher = ""
    key_ptr = 0
    for i in range(len(plain)):
        key_char = 0
        if len(key) > 0:
            # Ignore any value not in the expected range
            while key_ptr < len(key) and (key[key_ptr] > 25 or key[key_ptr] < 0):
                key_ptr += 1
            if key_ptr < len(key):
                key_char = key[key_ptr]
                key_ptr = (key_ptr + 1) % len(key)
        cipher += chr(((ord(plain[i]) - ord('a') + key_char) % 26) + ord('a'))
    return cipher

def fitness(k, t):
    """
    Evaluate the fitness of a key for decrypting the ciphertext.

    The fitness is based on the deviation from expected English letter frequencies.
    Lower fitness values indicate better keys (closer to English frequencies).

    Args:
        k (str): The candidate key.
        t (str): The ciphertext.

    Returns:
        float: The fitness score (sum of absolute differences from expected frequencies).
    """
    expected_frequencies = [
        0.085,  # a
        0.016,  # b
        0.0316, # c
        0.0387, # d
        0.121,  # e
        0.0218, # f
        0.0209, # g
        0.0496, # h
        0.0733, # i
        0.0022, # j
        0.0081, # k
        0.0421, # l
        0.0253, # m
        0.0717, # n
        0.0747, # o
        0.0207, # p
        0.001,  # q
        0.0633, # r
        0.0673, # s
        0.0894, # t
        0.0268, # u
        0.0106, # v
        0.0183, # w
        0.0019, # x
        0.0172, # y
        0.0011  # z
    ]

    # Sanitize the cipher text
    d = t.lower()
    d = ''.join(c for c in d if c.isalpha())

    # Decrypt using the key
    plain = decrypt(k, d)

    # Count occurrences of each character
    char_counts = [0] * 26
    for c in plain:
        if 'a' <= c <= 'z':
            char_counts[ord(c) - ord('a')] += 1

    # Calculate the total difference
    score = 0.0
    total_chars = len(plain)
    if total_chars == 0:
        return float('inf')  # or some high value
    for i in range(26):
        observed = char_counts[i] / total_chars
        score += abs(observed - expected_frequencies[i])

    return score