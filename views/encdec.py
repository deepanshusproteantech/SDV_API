import json
import base64
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
import os


fixed_key = b'kbewfujcdsmabcnalhehugr2y3hebsja'

# Encrypt JSON string
def encrypt_json(json_string: str, key: bytes):
    aesgcm = AESGCM(key)
    nonce = os.urandom(12)  # GCM requires a 12-byte nonce
    encrypted_data = aesgcm.encrypt(nonce, json_string.encode(), None)
    return base64.b64encode(nonce + encrypted_data).decode()

# Decrypt Base64-encoded string
def decrypt_json(encrypted_data_base64: str, key: bytes):
    encrypted_data = base64.b64decode(encrypted_data_base64)
    nonce = encrypted_data[:12]
    ciphertext = encrypted_data[12:]
    aesgcm = AESGCM(key)
    decrypted_data = aesgcm.decrypt(nonce, ciphertext, None)
    return decrypted_data.decode()






# # Usage
# json_data = {"name": "Alice", "age": 30, "city": "Wonderland"}
# json_string = json.dumps(json_data)

# # Encrypt
# encrypted_data = encrypt_json(json_string, fixed_key)
# print("Encrypted (Base64):", encrypted_data)

# #encrypted_data = "YWJjZGVmMDEyMzQ1UrIGrIWZ71bhRohoErI1cK/+5OR6qlCJgpiFFyeXXrnKjtYSgenhp/s9vQ0v5gtqrd/U/m/5G1zmFai0wg=="
# # Decrypt
# decrypted_json = decrypt_json(encrypted_data, fixed_key)
# print("Decrypted JSON:", decrypted_json)
