import sqlite3
import hashlib
from datetime import datetime

con = sqlite3.connect("banking.db")
con.execute("PRAGMA foreign_keys = ON")
cur = con.cursor()


cur.execute("""
CREATE TABLE IF NOT EXISTS users(
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT,
    role TEXT
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS accounts(
    account_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    name TEXT,
    balance REAL DEFAULT 0,
    phone TEXT,
    FOREIGN KEY(user_id) REFERENCES users(user_id)
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS transactions(
    transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
    account_id INTEGER,
    type TEXT,
    amount REAL,
    date TEXT,
    FOREIGN KEY(account_id) REFERENCES accounts(account_id)
)
""")

con.commit()



def password_hash(password):
    return hashlib.sha256(password.encode()).hexdigest()



def register():

    print("\n--- REGISTRATION ---")

    username = input("Enter username: ")
    password = input("Enter password: ")
    name = input("Enter your name: ")
    phone = input("Enter phone number: ")

    if len(username) < 3 or len(password) < 6:
        print("Username or password is too short!")
        return

    if not name.strip() or not phone.isdigit() or len(phone) != 10:
        print("Invalid name or phone number!")
        return

    try:
        cur.execute(
            "INSERT INTO users VALUES(NULL,?,?,?)",
            (username, password_hash(password), "customer")
        )

        user_id = cur.lastrowid

        cur.execute(
            "INSERT INTO accounts VALUES(NULL,?,?,?,?)",
            (user_id, name, 0, phone)
        )

        con.commit()

        print("Registration successful!")

    except sqlite3.IntegrityError:
        con.rollback()
        print("Username already exists!")



def login():

    print("\n--- LOGIN ---")

    username = input("Enter username: ")
    password = input("Enter password: ")

    cur.execute("""
    SELECT * FROM users
    WHERE username=? AND password=?
    """, (username, password_hash(password)))

    user = cur.fetchone()

    if user:
        print("Login successful!")
        print("Welcome", user[1])
        return user

    else:
        print("Invalid username or password!")
        return None



def create_account():

    print("\n--- CREATE ACCOUNT ---")

    username = input("Enter username: ")
    password = input("Enter password: ")
    name = input("Enter holder name: ")
    phone = input("Enter phone number: ")

    if len(username) < 3 or len(password) < 6:
        print("Invalid username or password!")
        return

    if not name.strip() or not phone.isdigit() or len(phone) != 10:
        print("Invalid name or phone number!")
        return

    try:
        cur.execute(
            "INSERT INTO users VALUES(NULL,?,?,?)",
            (username, password_hash(password), "customer")
        )

        user_id = cur.lastrowid

        cur.execute(
            "INSERT INTO accounts VALUES(NULL,?,?,?,?)",
            (user_id, name, 0, phone)
        )

        con.commit()

        print("Account created successfully!")

    except sqlite3.IntegrityError:
        con.rollback()
        print("Username already exists!")



def view_account(user):

    print("\n--- ACCOUNT DETAILS ---")

    if user[3] == "admin":

        cur.execute("SELECT * FROM accounts")

    else:

        cur.execute(
            "SELECT * FROM accounts WHERE user_id=?",
            (user[0],)
        )

    accounts = cur.fetchall()

    if len(accounts) == 0:
        print("No accounts found!")

    else:
        for a in accounts:

            print("\nAccount ID:", a[0])
            print("Name:", a[2])
            print("Balance:", a[3])
            print("Phone:", a[4])


def update_account(user):

    print("\n--- UPDATE ACCOUNT ---")

    try:
        account_id = int(input("Enter account ID: "))

        if user[3] == "admin":

            cur.execute(
                "SELECT * FROM accounts WHERE account_id=?",
                (account_id,)
            )

        else:

            cur.execute("""
            SELECT * FROM accounts
            WHERE account_id=? AND user_id=?
            """, (account_id, user[0]))

        account = cur.fetchone()

        if account is None:
            print("Account not found!")
            return

        name = input("Enter new name: ")
        phone = input("Enter new phone: ")

        if not name.strip() or not phone.isdigit() or len(phone) != 10:
            print("Invalid details!")
            return

        cur.execute("""
        UPDATE accounts
        SET name=?, phone=?
        WHERE account_id=?
        """, (name, phone, account_id))

        con.commit()

        print("Account updated successfully!")

    except ValueError:
        print("Enter a valid account ID!")


def delete_account():

    print("\n--- DELETE ACCOUNT ---")

    try:
        account_id = int(input("Enter account ID: "))

        cur.execute(
            "SELECT user_id FROM accounts WHERE account_id=?",
            (account_id,)
        )

        account = cur.fetchone()

        if account is None:
            print("Account not found!")
            return

        confirm = input("Are you sure? (yes/no): ")

        if confirm == "yes":

            cur.execute(
                "DELETE FROM transactions WHERE account_id=?",
                (account_id,)
            )

            cur.execute(
                "DELETE FROM accounts WHERE account_id=?",
                (account_id,)
            )

            cur.execute(
                "DELETE FROM users WHERE user_id=?",
                (account[0],)
            )

            con.commit()

            print("Account deleted successfully!")

        else:
            print("Deletion cancelled!")

    except ValueError:
        print("Invalid account ID!")



def deposit(user):

    print("\n--- DEPOSIT MONEY ---")

    try:
        account_id = int(input("Enter account ID: "))
        amount = float(input("Enter amount: "))

        if amount <= 0:
            print("Enter a positive amount!")
            return

        cur.execute("""
        SELECT balance FROM accounts
        WHERE account_id=? AND user_id=?
        """, (account_id, user[0]))

        account = cur.fetchone()

        if account is None:
            print("Account not found!")
            return

        cur.execute("""
        UPDATE accounts
        SET balance=balance+?
        WHERE account_id=?
        """, (amount, account_id))

        cur.execute("""
        INSERT INTO transactions
        VALUES(NULL,?,?,?,?)
        """, (
            account_id,
            "DEPOSIT",
            amount,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))

        con.commit()

        print("Money deposited successfully!")

    except ValueError:
        print("Enter a valid amount and account ID!")



def withdraw(user):

    print("\n--- WITHDRAW MONEY ---")

    try:
        account_id = int(input("Enter account ID: "))
        amount = float(input("Enter amount: "))

        if amount <= 0:
            print("Enter a positive amount!")
            return

        cur.execute("""
        SELECT balance FROM accounts
        WHERE account_id=? AND user_id=?
        """, (account_id, user[0]))

        account = cur.fetchone()

        if account is None:
            print("Account not found!")
            return

        if amount > account[0]:
            print("Insufficient balance!")
            return

        cur.execute("""
        UPDATE accounts
        SET balance=balance-?
        WHERE account_id=?
        """, (amount, account_id))

        cur.execute("""
        INSERT INTO transactions
        VALUES(NULL,?,?,?,?)
        """, (
            account_id,
            "WITHDRAW",
            amount,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))

        con.commit()

        print("Money withdrawn successfully!")

    except ValueError:
        print("Enter a valid amount and account ID!")



def transaction_history(user):

    print("\n--- TRANSACTION HISTORY ---")

    cur.execute("""
    SELECT transactions.*
    FROM transactions
    JOIN accounts
    ON transactions.account_id=accounts.account_id
    WHERE accounts.user_id=?
    """, (user[0],))

    records = cur.fetchall()

    if len(records) == 0:
        print("No transactions found!")

    else:
        for t in records:

            print("\nTransaction ID:", t[0])
            print("Account ID:", t[1])
            print("Type:", t[2])
            print("Amount:", t[3])
            print("Date:", t[4])



def admin_menu(user):

    while True:

        print("""
        ===== ADMIN MENU =====
        1. Create Account
        2. View Accounts
        3. Update Account
        4. Delete Account
        5. Logout
        """)

        choice = input("Enter choice: ")

        if choice == "1":
            create_account()

        elif choice == "2":
            view_account(user)

        elif choice == "3":
            update_account(user)

        elif choice == "4":
            delete_account()

        elif choice == "5":
            print("Admin logged out!")
            break

        else:
            print("Invalid choice!")



def customer_menu(user):

    while True:

        print("""
        ===== CUSTOMER MENU =====
        1. View Account
        2. Update Account
        3. Deposit Money
        4. Withdraw Money
        5. Transaction History
        6. Logout
        """)

        choice = input("Enter choice: ")

        if choice == "1":
            view_account(user)

        elif choice == "2":
            update_account(user)

        elif choice == "3":
            deposit(user)

        elif choice == "4":
            withdraw(user)

        elif choice == "5":
            transaction_history(user)

        elif choice == "6":
            print("Customer logged out!")
            break

        else:
            print("Invalid choice!")



def main():

    while True:

        print("""
        ==============================
          BANKING MANAGEMENT SYSTEM
        ==============================
        1. Register
        2. Login
        3. Exit
        """)

        choice = input("Enter choice: ")

        if choice == "1":

            register()

        elif choice == "2":

            user = login()

            if user is not None:

                if user[3] == "admin":
                    admin_menu(user)

                else:
                    customer_menu(user)

        elif choice == "3":

            print("Thank you for using our bank!")
            break

        else:

            print("Invalid choice!")



try:

    cur.execute("""
    INSERT OR IGNORE INTO users
    VALUES(NULL,?,?,?)
    """, ("admin", password_hash("admin123"), "admin"))

    con.commit()

    main()

except sqlite3.Error as e:

    print("Database Error:", e)

except Exception as e:

    print("Error:", e)

finally:

    con.close()

