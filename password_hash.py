import bcrypt

# Plain password
password = "securepassword"

# Generate salt and hash the password
hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

# Convert to string (optional: if needed for database insertion)
hashed_password_str = hashed_password.decode('utf-8')

print(hashed_password_str)