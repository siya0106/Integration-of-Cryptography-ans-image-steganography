import random
import string
from tkinter import *
from tkinter import filedialog
from PIL import Image, ImageTk
from stegano import lsb
import os
import json  # To store keys in a structured format

# Global variables
filename = None
shift_keys = []
vigenere_keys = []

# Functions for hybrid cryptographic model
def generate_shift_key(plain_text):
    keys = []
    words = plain_text.split()
    for word in words:
        length = len(word)
        max_key_length = length ** length
        key = random.randint(0, max_key_length)
        keys.append(key)
    return keys

def shift_cipher_encrypt(word, key):
    cipher_text = ""
    for char in word:
        if char.isalpha():
            if char.islower():
                shifted = chr(((ord(char) - ord('a') + key) % 26) + ord('a'))
            else:
                shifted = chr(((ord(char) - ord('A') + key) % 26) + ord('A'))
        else:
            shifted = char
        cipher_text += shifted
    return cipher_text

def shift_cipher_decrypt(word, key):
    cipher_text = ""
    for char in word:
        if char.isalpha():
            if char.islower():
                shifted = chr(((ord(char) - ord('a') - key) % 26) + ord('a'))
            else:
                shifted = chr(((ord(char) - ord('A') - key) % 26) + ord('A'))
        else:
            shifted = char
        cipher_text += shifted
    return cipher_text

def generate_vigenere_key(word):
    key_length = len(word)
    key = ''.join(random.choice(string.ascii_letters) for _ in range(key_length))
    return key

def vigenere_cipher_encrypt(word, key):
    cipher_text = ""
    for i, char in enumerate(word):
        if char.isalpha():
            shift = ord(key[i % len(key)]) - (ord('a') if char.islower() else ord('A'))
            if char.islower():
                shifted = chr(((ord(char) - ord('a') + shift) % 26) + ord('a'))
            else:
                shifted = chr(((ord(char) - ord('A') + shift) % 26) + ord('A'))
        else:
            shifted = char
        cipher_text += shifted
    return cipher_text

def vigenere_cipher_decrypt(word, key):
    decrypted_text = ""
    for i, char in enumerate(word):
        if char.isalpha():
            shift = ord(key[i % len(key)]) - (ord('a') if char.islower() else ord('A'))
            if char.islower():
                shifted = chr(((ord(char) - ord('a') - shift) % 26) + ord('a'))
            else:
                shifted = chr(((ord(char) - ord('A') - shift) % 26) + ord('A'))
        else:
            shifted = char
        decrypted_text += shifted
    return decrypted_text

def encrypt_message(message):
    global shift_keys, vigenere_keys
    # Shift cipher
    shift_keys = generate_shift_key(message)
    cipher_text1 = ""
    words = message.split()
    for i, word in enumerate(words):
        cipher_text1 += shift_cipher_encrypt(word, shift_keys[i]) + " "
    cipher_text1 = cipher_text1.strip()

    # Vigenère cipher
    vigenere_keys = [generate_vigenere_key(word) for word in cipher_text1.split()]
    cipher_text2 = ""
    cipher_text1_words = cipher_text1.split()
    for i, word in enumerate(cipher_text1_words):
        cipher_text2 += vigenere_cipher_encrypt(word, vigenere_keys[i]) + " "
    cipher_text2 = cipher_text2.strip()

    return cipher_text2

def decrypt_message(cipher_text):
    global shift_keys, vigenere_keys
    # Decrypting the Vigenère cipher to get back to Cipher Text 1
    decrypted_text1 = ""
    cipher_text_words = cipher_text.split()
    for i, word in enumerate(cipher_text_words):
        decrypted_text1 += vigenere_cipher_decrypt(word, vigenere_keys[i]) + " "
    decrypted_text1 = decrypted_text1.strip()

    # Decrypting the shift cipher to get back to the plain text
    decrypted_text2 = ""
    decrypted_text1_words = decrypted_text1.split()
    for i, word in enumerate(decrypted_text1_words):
        decrypted_text2 += shift_cipher_decrypt(word, shift_keys[i]) + " "
    decrypted_text2 = decrypted_text2.strip()

    return decrypted_text2

# Function to save keys to a file
def save_keys(image_filename, shift_keys, vigenere_keys):
    keys_filename = f"{image_filename.rsplit('.', 1)[0]}_keys.json"
    keys_data = {
        'shift_keys': shift_keys,
        'vigenere_keys': vigenere_keys
    }
    with open(keys_filename, 'w') as f:
        json.dump(keys_data, f)

# Function to load keys from a file
def load_keys(image_filename):
    keys_filename = f"{image_filename.rsplit('.', 1)[0]}_keys.json"
    if os.path.exists(keys_filename):
        with open(keys_filename, 'r') as f:
            keys_data = json.load(f)
            return keys_data['shift_keys'], keys_data['vigenere_keys']
    return None, None

def showimage():
    global filename
    filename = filedialog.askopenfilename(initialdir='.', title='Select Image File',
                                          filetypes=(("PNG file", "*.png"), ("JPG file", "*.jpg"), ("All files", "*.*")))
    if filename:
        img = Image.open(filename)
        img = ImageTk.PhotoImage(img)
        lbl.configure(image=img, width=250, height=250)
        lbl.image = img

def Hide():
    global filename, vigenere_keys, shift_keys
    message = text1.get(1.0, END).strip()
    if filename and message:
        encrypted_message = encrypt_message(message)
        # Create the new filename with '_hidden' suffix
        hidden_filename = f"{filename.rsplit('.', 1)[0]}_hidden.png"
        secret = lsb.hide(filename, encrypted_message)
        secret.save(hidden_filename)
        # Save the keys to a JSON file for later retrieval
        save_keys(filename, shift_keys, vigenere_keys)
        # Clear the text box
        text1.delete(1.0, END)
        print(f"Encrypted Message: {encrypted_message}")
        print(f"Hidden image saved as: {hidden_filename}")

def Show():
    global filename, vigenere_keys, shift_keys
    if filename:
        encrypted_message = lsb.reveal(filename)
        if encrypted_message:
            # Load the keys from the file
            shift_keys, vigenere_keys = load_keys(filename)
            if shift_keys and vigenere_keys:
                decrypted_message = decrypt_message(encrypted_message)
                text1.delete(1.0, END)
                text1.insert(END, decrypted_message)
                print(f"Decrypted Message: {decrypted_message}")
            else:
                print("Error: Keys not found for decryption.")

# GUI setup
root = Tk()
root.title("Steganography - Hiding a Secret Text Message in an Image")
root.geometry("700x500+150+180")
root.resizable(False, False)
root.configure(bg="#2f4155")

# Icon
image_icon = PhotoImage(file="logo.jpg")
root.iconphoto(False, image_icon)

# Logo
logo = PhotoImage(file="logo.png")
Label(root, image=logo, bg="#2f4155").place(x=10, y=0)

Label(root, text="Integration of Cryptographic Model with Image Steganography", bg="#2d4155", fg="white", font="arial 15 bold").place(x=100, y=20)

# First frame
f = Frame(root, bd=3, bg="black", width=340, height=280, relief=GROOVE)
f.place(x=10, y=80)

lbl = Label(f, bg="black")
lbl.place(x=40, y=10)

# Second frame
frame2 = Frame(root, bd=3, width=340, height=280, bg="white", relief=GROOVE)
frame2.place(x=350, y=80)

text1 = Text(frame2, font="Robot 20", bg="white", fg="black", relief=GROOVE, wrap=WORD)
text1.place(x=0, y=0, width=320, height=295)

scrollbar1 = Scrollbar(frame2)
scrollbar1.place(x=320, y=0, height=300)

scrollbar1.configure(command=text1.yview)
text1.configure(yscrollcommand=scrollbar1.set)

# Buttons
Button(root, text="Open Image", width=12, height=2, font="arial 14 bold", command=showimage).place(x=20, y=370)
Button(root, text="Hide Data", width=12, height=2, font="arial 14 bold", command=Hide).place(x=180, y=370)
Button(root, text="Show Data", width=12, height=2, font="arial 14 bold", command=Show).place(x=340, y=370)
Button(root, text="Exit", width=12, height=2, font="arial 14 bold", command=lambda: root.quit()).place(x=500, y=370)

root.mainloop()
