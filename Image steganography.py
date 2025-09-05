from tkinter import *
import tkinter as tk
from tkinter import filedialog
from PIL import Image, ImageTk
import os
from stegano import lsb
import random

# Global variable for filename
filename = None

# Encryption and Decryption Functions
def pad_message(message, length=8):
    original_length = len(message)
    if original_length < length:
        return message + ('#' * (length - original_length)) + str(original_length)
    return message + str(original_length)

def remove_padding(message):
    if message[-1].isdigit():
        original_length = int(message[-1])
        return message[:original_length]
    return message

def shift_cipher_encrypt(text, shift_keys):
    return ''.join(
        chr(((ord(char) - 32 + shift_keys[i]) % 95) + 32) if 32 <= ord(char) <= 126 else char
        for i, char in enumerate(text)
    )

def shift_cipher_decrypt(text, shift_keys):
    return ''.join(
        chr(((ord(char) - 32 - shift_keys[i]) % 95) + 32) if 32 <= ord(char) <= 126 else char
        for i, char in enumerate(text)
    )

def generate_shift_keys(length):
    key_space = length ** length
    return [random.randint(0, key_space) for _ in range(length)]

def vigenere_encrypt(char_sequence, key):
    return ''.join(
        chr(((ord(c) - 32 + ord(k) - 32) % 95) + 32) if 32 <= ord(c) <= 126 else c
        for c, k in zip(char_sequence, key)
    )

def vigenere_decrypt(char_sequence, key):
    return ''.join(
        chr(((ord(c) - 32 - (ord(k) - 32)) % 95) + 32) if 32 <= ord(c) <= 126 else c
        for c, k in zip(char_sequence, key)
    )

def encrypt_message(message, word=None):
    words = message.split()
    padded_words = [pad_message(word) for word in words]
    shift_keys_list = [generate_shift_keys(len(word)) for word in padded_words]

    cipher_text1 = [shift_cipher_encrypt(word, shift_keys_list[i]) for i, word in enumerate(padded_words)]

    vigenere_keys = [''.join(chr(random.randint(32, 126)) for _ in range(len(word))) for word in padded_words]

    cipher_text2 = [vigenere_encrypt(c, k) for c, k in zip(word, vigenere_keys[i]) for i, word in enumerate(cipher_text1)]

    return cipher_text1, shift_keys_list, vigenere_keys, cipher_text2

def decrypt_message(cipher_text1, shift_keys_list, vigenere_keys, cipher_text2):
    decrypted_words = []

    for i, word_variants in enumerate(cipher_text2):
        decrypted_variant = ''.join(vigenere_decrypt(c, k) for c, k in zip(word_variants, vigenere_keys[i]))
        decrypted_word = shift_cipher_decrypt(decrypted_variant, shift_keys_list[i])
        decrypted_words.append(remove_padding(decrypted_word))

    return ' '.join(decrypted_words)

# GUI Functions
def showimage():
    global filename
    filename = filedialog.askopenfilename(initialdir=os.getcwd(), title='Select Image File',
                                          filetypes=(("PNG file" )))
    if filename:
        img = Image.open(filename)
        img = ImageTk.PhotoImage(img)
        lbl.configure(image=img, width=250, height=250)
        lbl.image = img

def Hide():
    global filename
    message = text1.get(1.0, END).strip()
    if filename and message:
        # Encrypt the message
        cipher_text1, shift_keys_list, vigenere_keys, cipher_text2 = encrypt_message(message)
        encrypted_message = ' '.join([''.join(word) for word in cipher_text2])


def Show():
    global filename
    if filename:
        # Reveal the encrypted message from the image
        encrypted_message = lsb.reveal(filename)
        if encrypted_message:
            # Decrypt the message
            cipher_text2 = [list(word) for word in encrypted_message.split()]
            cipher_text1 = [''.join(word) for word in cipher_text2]
            shift_keys_list = [generate_shift_keys(len(word)) for word in cipher_text1]
            vigenere_keys = [''.join(chr(random.randint(32, 126)) for _ in range(len(word))) for word in cipher_text1]

            decrypted_message = decrypt_message(cipher_text1, shift_keys_list, vigenere_keys, cipher_text2)
            text1.delete(1.0, END)
            text1.insert(END, decrypted_message)
            print("Message decrypted and displayed.")

def save():
    global filename
    if filename:
        secret = lsb.hide(filename, text1.get(1.0, END))
        secret.save('hidden.png')

# GUI Setup
root = Tk()
root.title("Stego Crypt A new approach towards security")
root.geometry("700x500+150+180")
root.resizable(False, False)
root.configure(bg="#2f4155")

# icon
image_icon = PhotoImage(file="logo.jpg")
root.iconphoto(False, image_icon)

# logo
logo = PhotoImage(file="logo.png")
Label(root, image=logo, bg="#2f4155").place(x=10, y=0)

Label(root, text="Integration of Cryptographic Model with Image Steganography By Sumer", bg="#2d4155", fg="white", font="arial 15 bold").place(x=100, y=20)

# first frame
f = Frame(root, bd=3, bg="black", width=340, height=280, relief=GROOVE)
f.place(x=10, y=80)

lbl = Label(f, bg="black")
lbl.place(x=40, y=10)

# second frame
frame2 = Frame(root, bd=3, width=340, height=280, bg="white", relief=GROOVE)
frame2.place(x=350, y=80)

text1 = Text(frame2, font="Robot 20", bg="white", fg="black", relief=GROOVE, wrap=WORD)
text1.place(x=0, y=0, width=320, height=295)

scrollbar1 = Scrollbar(frame2)
scrollbar1.place(x=320, y=0, height=300)

scrollbar1.configure(command=text1.yview)
text1.configure(yscrollcommand=scrollbar1.set)

# third frame
frame3 = Frame(root, bd=3, bg="#2f4155", width=330, height=100, relief=GROOVE)
frame3.place(x=10, y=370)

Button(frame3, text="Open Image", width=10, height=2, font="arial 14 bold", command=showimage).place(x=20, y=30)
Button(frame3, text="Save Image", width=10, height=2, font="arial 14 bold", command=save).place(x=180, y=30)
Label(frame3, text="Picture, Image, Photo File", bg="#2f4155", fg="yellow").place(x=20, y=5)

# fourth Frame
frame4 = Frame(root, bd=3, bg="#2f4155", width=330, height=100, relief=GROOVE)
frame4.place(x=360, y=370)

Button(frame4, text="Hide Data", width=10, height=2, font="arial 14 bold", command=Hide).place(x=20, y=30)
Button(frame4, text="Show Data", width=10, height=2, font="arial 14 bold", command=Show).place(x=180, y=30)
Label(frame4, text="Picture, Image, Photo File", bg="#2f4155", fg="yellow").place(x=20, y=5)

root.mainloop()