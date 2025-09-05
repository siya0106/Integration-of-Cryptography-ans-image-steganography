import random
import string
import json
import os
from tkinter import *
from tkinter import filedialog
from PIL import Image, ImageTk
from stegano import lsb

# Global variables
filename = None
shift_keys_list = []
vigenere_keys = []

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
    return [random.randint(0, 94) for _ in range(length)]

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

def encrypt_message(message):
    global shift_keys_list, vigenere_keys
    words = message.split()
    padded_words = [pad_message(word) for word in words]
    shift_keys_list = [generate_shift_keys(len(word)) for word in padded_words]
    cipher_text1 = [shift_cipher_encrypt(word, shift_keys_list[i]) for i, word in enumerate(padded_words)]
    vigenere_keys = [''.join(chr(random.randint(32, 126)) for _ in range(len(word))) for word in padded_words]
    cipher_text2 = ' '.join([vigenere_encrypt(word, vigenere_keys[i]) for i, word in enumerate(cipher_text1)])
    return cipher_text2

def decrypt_message(cipher_text):
    global shift_keys_list, vigenere_keys
    words = cipher_text.split()
    decrypted_vigenere = [vigenere_decrypt(words[i], vigenere_keys[i]) for i in range(len(words))]
    decrypted_words = [shift_cipher_decrypt(decrypted_vigenere[i], shift_keys_list[i]) for i in range(len(words))]
    return ' '.join(remove_padding(word) for word in decrypted_words)

def save_keys(image_filename):
    keys_filename = f"{image_filename.rsplit('.', 1)[0]}_keys.json"
    keys_data = {'shift_keys_list': shift_keys_list, 'vigenere_keys': vigenere_keys}
    with open(keys_filename, 'w') as f:
        json.dump(keys_data, f)

def load_keys(image_filename):
    keys_filename = f"{image_filename.rsplit('.', 1)[0]}_keys.json"
    if os.path.exists(keys_filename):
        with open(keys_filename, 'r') as f:
            keys_data = json.load(f)
            return keys_data['shift_keys_list'], keys_data['vigenere_keys']
    return None, None

def showimage():
    global filename
    filename = filedialog.askopenfilename(initialdir='.', title='Select Image File',
                                          filetypes=(('PNG file', '*.png'), ('JPG file', '*.jpg'), ('All files', '*.*')))
    if filename:
        img = Image.open(filename)
        img = ImageTk.PhotoImage(img)
        lbl.configure(image=img, width=250, height=250)
        lbl.image = img

def Hide():
    global filename
    message = text1.get(1.0, END).strip()
    if filename and message:
        encrypted_message = encrypt_message(message)
        hidden_filename = f"{filename.rsplit('.', 1)[0]}_hidden.png"
        secret = lsb.hide(filename, encrypted_message)
        secret.save(hidden_filename)
        save_keys(filename)
        text1.delete(1.0, END)
        print(f"Encrypted Message: {encrypted_message}")
        print(f"Hidden image saved as: {hidden_filename}")

def Show():
    global filename, shift_keys_list, vigenere_keys
    if filename:
        encrypted_message = lsb.reveal(filename)
        shift_keys_list, vigenere_keys = load_keys(filename)
        if encrypted_message and shift_keys_list and vigenere_keys:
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

image_icon = PhotoImage(file="logo.jpg")
root.iconphoto(False, image_icon)

logo = PhotoImage(file="logo.png")
Label(root, image=logo, bg="#2f4155").place(x=10, y=0)
Label(root, text="Integration of Cryptographic Model with Image Steganography", bg="#2d4155", fg="white", font="arial 15 bold").place(x=100, y=20)

f = Frame(root, bd=3, bg="black", width=340, height=280, relief=GROOVE)
f.place(x=10, y=80)
lbl = Label(f, bg="black")
lbl.place(x=40, y=10)

frame2 = Frame(root, bd=3, width=340, height=280, bg="white", relief=GROOVE)
frame2.place(x=350, y=80)
text1 = Text(frame2, font="Robot 20", bg="white", fg="black", relief=GROOVE, wrap=WORD)
text1.place(x=0, y=0, width=320, height=295)

scrollbar1 = Scrollbar(frame2)
scrollbar1.place(x=320, y=0, height=300)
scrollbar1.configure(command=text1.yview)
text1.configure(yscrollcommand=scrollbar1.set)

Button(root, text="Open Image", width=12, height=2, font="arial 14 bold", command=showimage).place(x=20, y=370)
Button(root, text="Hide Data", width=12, height=2, font="arial 14 bold", command=Hide).place(x=180, y=370)
Button(root, text="Show Data", width=12, height=2, font="arial 14 bold", command=Show).place(x=340, y=370)
Button(root, text="Exit", width=12, height=2, font="arial 14 bold", command=lambda: root.quit()).place(x=500, y=370)

root.mainloop()
