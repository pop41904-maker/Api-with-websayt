# Link API - "http://localhost:8000/user"
# All module
import sqlite3 as sq, hashlib, uuid
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr, Field

# Variables
app = FastAPI()
db_path = 'data.db'
data_base_error = HTTPException(status_code=401, detail="Error data base")

# Deffense CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Classes For API
class UserSchema(BaseModel):
    name: str = Field(min_length=2, max_length=18)
    email: EmailStr
    password: str = Field(min_length=6)
class GetUserEmail(BaseModel):
    email: EmailStr
    password: str
class GetUserName(BaseModel):
    name: str
    password: str

# Hashing data
def hash_data(password: str, salt: str = None) -> dict:
    if salt is None:
        salt = uuid.uuid4().hex
    hash_password = hashlib.sha512((password + salt).encode()).hexdigest()
    return {"password": hash_password, "salt": salt}
# Get salt func
def get_salt(user_name: str) -> str:
    conn = None
    try:
        conn = sq.connect(db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT salt FROM Users WHERE name = ?", (user_name,))
        salt = cursor.fetchone()
        if salt is None or salt[0] is None:
            return "Error"
        return salt[0]
    except sq.Error:
        return "Error"
    finally:
        if conn:
            conn.close()
def get_salt_by_email(user_email: str) -> str:
    conn = None
    try:
        conn = sq.connect(db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT salt FROM Users WHERE email = ?", (user_email,))
        salt = cursor.fetchone()
        if salt is None or salt[0] is None:
            return "Error"
        return salt[0]
    except sq.Error:
        return "Error"
    finally:
        if conn:
            conn.close()
# Creating Tables
try:
    conn = sq.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("""CREATE TABLE IF NOT EXISTS Users(
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL UNIQUE,
        email TEXT NOT NULL,
        password TEXT NOT NULL,
        salt TEXT NOT NULL
    )""")
    conn.commit()
finally:
    conn.close()

# Create User
@app.post("/user", tags=['Create User'])
def sign_up(User: UserSchema) -> dict:
    conn = None
    try:
        conn = sq.connect(db_path)
        cursor = conn.cursor()
        hashed_result = hash_data(User.password)
        password_hash = hashed_result["password"]
        salt = hashed_result["salt"]
        
        cursor.execute("INSERT INTO Users(name, email, password, salt) VALUES(?,?,?,?)", (User.name, User.email, password_hash, salt))
        conn.commit()
        return {"message": "User Created"}
        
    except sq.IntegrityError:
        raise HTTPException( status_code=400,   detail="User with this name already exists")
    except sq.Error:
        raise data_base_error
    finally:
        if conn:
            conn.close()

# Sign In for login
@app.post("/user/name", tags=['Get user'])
def get_user_login(User: GetUserName) -> dict:
    conn = None
    try:
        conn = sq.connect(db_path)
        cursor = conn.cursor()
        salt = get_salt(User.name)
        if salt == "Error":
            raise HTTPException(status_code=401, detail="User not found with that data ")
        password = hash_data(User.password, salt)["password"]
        cursor.execute("SELECT * FROM Users WHERE name = ? AND password = ? AND salt = ?", (User.name, password, salt))
        Answer = cursor.fetchone()
        if Answer is None:
            raise HTTPException(status_code=401, detail="Uncorrect name or password user")
        return {"User": {
                    "Id": Answer[0],
                    "Name": Answer[1],
                    "Email": Answer[2]
                }}
    except sq.Error:
        raise data_base_error
    finally:
        if conn:
            conn.close()

# Sign In for all 
@app.post("/user/all", tags=['Get user'])
def get_user_all(User: UserSchema) -> dict:
    conn = None
    try:
        salt = get_salt_by_email(User.email)
        if salt == "Error":
            raise HTTPException(status_code=401, detail="Uncorrect email or name")
        password = hash_data(User.password, salt)["password"]
        
        conn = sq.connect(db_path)
        cursor = conn.cursor()
        cursor.execute( "SELECT * FROM Users WHERE name = ? AND email = ? AND password = ? AND salt = ?", (User.name, User.email, password, salt))
        Answer = cursor.fetchone()

        if Answer is None:
            raise HTTPException(status_code=401, detail="Uncorrect email or password user")
            
        return {"User": {
            "Id": Answer[0],
            "Name": Answer[1],
            "Email": Answer[2]
        }}
    except sq.Error:
        raise data_base_error
    finally:
        if conn:
            conn.close()

# Sign In for email
@app.post("/user/email", tags=['Get user'])
def get_user_email(User: GetUserEmail) -> dict:
    conn = None
    try:
        salt = get_salt_by_email(User.email)
        if salt == "Error":
            raise HTTPException(status_code=401, detail="Uncorrect email or password user")
        
        password = hash_data(User.password, salt)["password"]

        conn = sq.connect(db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM Users WHERE email = ? AND password = ? AND salt = ?", (User.email, password, salt))
        Answer = cursor.fetchone()

        if Answer is None:
            raise HTTPException(status_code=401, detail="Uncorrect email or password user")
        return {"User": {
            "Id": Answer[0],
            "Name": Answer[1],
            "Email": Answer[2]
        }}
    except sq.Error:
        raise data_base_error
    finally:
        if conn:
            conn.close()

# Delete user
@app.delete("/user", tags=['Delete User'])
def delete_user(User: UserSchema) -> dict:
    conn = None
    try:
        conn = sq.connect(db_path)
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM Users WHERE name = ?", (User.name,))
        user_data = cursor.fetchone()
        if user_data is None:
            raise HTTPException(status_code=401, detail="User not found")
        
        salt = get_salt(User.name)
        if salt == "Error":
            raise HTTPException(status_code=401, detail="Uncorrect Name")
        
        password = hash_data(User.password, salt)["password"]
        cursor.execute("SELECT * FROM Users WHERE name = ? AND email = ? AND password = ? AND salt = ?", (User.name, User.email, password, salt))

        user_check = cursor.fetchone()
        if user_check is None or user_check[0] is None:
            raise HTTPException(status_code=401, detail="Incorrect data.")
        
        cursor.execute("DELETE FROM Users WHERE name = ? AND email = ? AND password = ? AND salt = ?", (User.name, User.email, password, salt))
        conn.commit()

        return {"User status": "Delete"}
    except sq.Error:
        raise data_base_error
    finally:
        if conn:
            conn.close()

# Update user data
@app.put("/user/data", tags=['Update user data'])
def update_data(UserOldData: UserSchema, UserNewData: UserSchema) -> dict :
    conn = None
    try:
        conn = sq.connect(db_path)
        cursor = conn.cursor()
        # Check User for update data trueble user
        cursor.execute("SELECT * FROM Users WHERE name = ?", (UserOldData.name,))
        user_data = cursor.fetchone()
        if user_data is None:
            raise HTTPException(status_code=401, detail="User not found")
        salt = get_salt(UserOldData.name)
        if salt == "Error":
            raise HTTPException(status_code=401, detail="Uncorrect Name")
        password = hash_data(UserOldData.password, salt)["password"]
        cursor.execute("SELECT * FROM Users WHERE name = ? AND email = ? AND password = ? AND salt = ?", (UserOldData.name, UserOldData.email, password, salt))
        user_check = cursor.fetchone()
        if user_check is None or user_check[0] is None:
            raise HTTPException(status_code=401, detail="Incorrect data.")

        # Update user part
        hash_passwor_new = hash_data(UserNewData.password, salt)['password']
        cursor.execute("""
            UPDATE Users
            SET name = ?, email = ?, password = ?, salt = ?
            WHERE name = ? AND email = ? AND password = ? AND salt = ?
        """,(UserNewData.name, UserNewData.email, hash_passwor_new, salt, UserOldData.name, UserOldData.email, password, salt))
        conn.commit()

        return {"User status update": True}
    except sq.Error:
        raise data_base_error
    finally:
        if conn:
            conn.close()