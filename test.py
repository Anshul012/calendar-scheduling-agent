from utils.password import hash_password, verify_password

password = "John@123"

# Generate hash
hashed = hash_password(password)

print("Original:", password)
print("Hashed:", hashed)

# Verify correct password
print(verify_password("John@123", hashed))

# Verify incorrect password
print(verify_password("WrongPassword", hashed))