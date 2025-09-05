import random
import json
import string
import zlib
import base64
from tkinter import *
from tkinter import filedialog
from PIL import Image, ImageTk
from stegano import lsb

filename = None
shift_keys = []
vigenere_key = ""

def generate_shift_key(plain_text):
    return [random.randint(0, 95) for _ in plain_text]

def shift_cipher_encrypt(message, shift_keys):
    cipher_text = ""
    for i, char in enumerate(message):
        if 32 <= ord(char) <= 126:
            shifted = chr(((ord(char) - 32 + shift_keys[i]) % 95) + 32)
        else:
            shifted = char
        cipher_text += shifted
    return cipher_text

def shift_cipher_decrypt(message, shift_keys):
    decrypted_text = ""
    for i, char in enumerate(message):
        if 32 <= ord(char) <= 126:
            shifted = chr(((ord(char) - 32 - shift_keys[i]) % 95) + 32)
        else:
            shifted = char
        decrypted_text += shifted
    return decrypted_text

def generate_vigenere_key(message):
    return ''.join(random.choice(string.ascii_letters) for _ in message)

def vigenere_cipher_encrypt(message, vigenere_key):
    cipher_text = ""
    for i, char in enumerate(message):
        if 32 <= ord(char) <= 126:
            shift = ord(vigenere_key[i % len(vigenere_key)]) - 32
            shifted = chr(((ord(char) - 32 + shift) % 95) + 32)
        else:
            shifted = char
        cipher_text += shifted
    return cipher_text

def vigenere_cipher_decrypt(message, vigenere_key):
    decrypted_text = ""
    for i, char in enumerate(message):
        if 32 <= ord(char) <= 126:
            shift = ord(vigenere_key[i % len(vigenere_key)]) - 32
            shifted = chr(((ord(char) - 32 - shift) % 95) + 32)
        else:
            shifted = char
        decrypted_text += shifted
    return decrypted_text

def encrypt_message(message):
    global shift_keys, vigenere_key
    shift_keys = generate_shift_key(message)
    cipher_text1 = shift_cipher_encrypt(message, shift_keys)

    vigenere_key = generate_vigenere_key(cipher_text1)
    cipher_text2 = vigenere_cipher_encrypt(cipher_text1, vigenere_key)

    print(f"Shift Keys: {shift_keys}\n")
    print(f"Cipher Text 1: {cipher_text1}\n")
    print(f"Vigenère Key: {vigenere_key}\n")
    print(f"Cipher Text 2: {cipher_text2}\n")

    return cipher_text2

def decrypt_message(cipher_text):
    global shift_keys, vigenere_key
    decrypted_text1 = vigenere_cipher_decrypt(cipher_text, vigenere_key)
    decrypted_text2 = shift_cipher_decrypt(decrypted_text1, shift_keys)

    return decrypted_text2

def showimage():
    global filename
    filename = filedialog.askopenfilename(initialdir='.', title='Select Image File',
                                          filetypes=(("PNG file", "*.png"), ("JPG file", "*.jpg"), ("All files", "*.*")))
    if filename:
        img = Image.open(filename)
        img = img.resize((250, 250), Image.Resampling.LANCZOS)
        img = ImageTk.PhotoImage(img)
        lbl.configure(image=img)
        lbl.image = img

def Hide():
    global filename, shift_keys, vigenere_key
    message = text1.get(1.0, END).strip()
    if filename and message:
        try:
            # Encrypt the message
            encrypted_message = encrypt_message(message)

            # Combine all data into a JSON string
            combined_message = json.dumps({
                "encrypted_message": encrypted_message,
                "shift_keys": shift_keys,
                "vigenere_key": vigenere_key
            })

            # Compress the JSON string with zlib
            compressed_message = zlib.compress(combined_message.encode(), level=zlib.Z_BEST_COMPRESSION)

            # Encode compressed bytes to a base64 string for safe hiding
            encoded_message = base64.b64encode(compressed_message).decode()

            # Check if the message fits within the image’s capacity
            img = Image.open(filename)
            width, height = img.size
            max_capacity = width * height * 1  # 1 bit per pixel
            message_size = len(encoded_message) * 8  # Convert to bits

            if message_size > max_capacity:
                raise ValueError(f"The message is too large: {message_size} bits. Maximum capacity: {max_capacity} bits.")

            # Save the hidden image
            hidden_filename = f"{filename.rsplit('.', 1)[0]}_hidden.png"
            secret = lsb.hide(filename, encoded_message)
            secret.save(hidden_filename)

            # Clear the text box
            text1.delete(1.0, END)
            print(f"Encrypted Message: {encrypted_message}\n")
            print(f"Hidden image saved as: {hidden_filename}\n")
        except Exception as e:
            print(f"Error during encryption or hiding: {str(e)}")


def Show():
    global filename, shift_keys, vigenere_key
    if filename:
        try:
            # Retrieve the hidden message from the image
            encoded_message = lsb.reveal(filename)
            if encoded_message:
                try:
                    # Decode base64 back to bytes
                    compressed_message = base64.b64decode(encoded_message)

                    # Decompress the message
                    combined_message = zlib.decompress(compressed_message).decode()

                    # Deserialize JSON
                    data = json.loads(combined_message)
                    encrypted_message = data["encrypted_message"]
                    shift_keys = data["shift_keys"]
                    vigenere_key = data["vigenere_key"]

                    # Decrypt the message
                    decrypted_message = decrypt_message(encrypted_message)

                    # Display the decrypted message
                    text1.delete(1.0, END)
                    text1.insert(END, decrypted_message)
                    print(f"Decrypted Message: {decrypted_message}")
                except (json.JSONDecodeError, KeyError, ValueError) as e:
                    print(f"Error: {str(e)}")
            else:
                print("Error: No hidden message found.")
        except Exception as e:
            print(f"Error during revealing: {str(e)}")


root = Tk()
root.title("Integration of Cryptographic Model with Image Steganography")
root.geometry("700x500+150+180")
root.resizable(False, False)
root.configure(bg="#2f4155")

# Icon
image_icon = PhotoImage(file="logo.jpg")
root.iconphoto(False, image_icon)

# Logo
logo = PhotoImage(file="logo.png")
Label(root, image=logo, bg="#2f4155").place(x=10, y=0)

Label(root, text="StegaCrypt: Secret Encryption Beneath the Surface of Images", bg="#2d4155", fg="white",
      font="arial 15 bold").place(x=100, y=30)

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

# Third frame
frame3 = Frame(root, bd=3, bg="#2f4155", width=330, height=100, relief=GROOVE)
frame3.place(x=10, y=370)

Button(frame3, text="Open Image", width=10, height=2, font="arial 14 bold", command=showimage).place(x=20, y=30)
Button(frame3, text="Save Image", width=10, height=2, font="arial 14 bold", command=Hide).place(x=180, y=30)
Label(frame3, text="Picture, Image, Photo File", bg="#2f4155", fg="yellow").place(x=20, y=5)

# Fourth frame
frame4 = Frame(root, bd=3, bg="#2f4155", width=330, height=100, relief=GROOVE)
frame4.place(x=360, y=370)

Button(frame4, text="Hide Data", width=10, height=2, font="arial 14 bold", command=Hide).place(x=20, y=30)
Button(frame4, text="Show Data", width=10, height=2, font="arial 14 bold", command=Show).place(x=180, y=30)
Label(frame4, text="Encrypt and Hide the Data", bg="#2f4155", fg="yellow").place(x=20, y=5)

root.mainloop()