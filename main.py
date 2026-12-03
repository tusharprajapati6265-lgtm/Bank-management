import random
import string
import json
import os


class Bank:
    # data.json is stored in the same folder as this script
    database = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.json")
    data = []

    # load data safely (missing file, empty file, or bad content -> empty list)
    if os.path.exists(database):
        try:
            with open(database, "r") as fs:
                loaded = json.load(fs)
                data = loaded if isinstance(loaded, list) else []
        except (json.JSONDecodeError, OSError):
            data = []

    @classmethod
    def __update(cls):
        with open(cls.database, "w") as fs:
            json.dump(cls.data, fs, indent=4)

    @classmethod
    def __generate_account(cls):
        while True:
            digit = random.choices(string.digits, k=3)
            alpha = random.choices(string.ascii_letters, k=2)
            special = random.choices("!@#$%&*", k=1)
            all_chars = digit + alpha + special
            random.shuffle(all_chars)
            account = "".join(all_chars)
            # make sure the account number is unique
            if not any(i.get("accountNo.") == account for i in cls.data):
                return account

    @classmethod
    def __find_user(cls, accountno, pin):
        for i in cls.data:
            if i.get("accountNo.") == accountno and i.get("pin") == pin:
                return i
        return None

    def __login(self):
        accountno = input("Enter your account number: ")
        try:
            pin = int(input("Enter your pin: "))
        except ValueError:
            print("PIN must be a number.")
            return None
        user = Bank.__find_user(accountno, pin)
        if user is None:
            print("User does not exist or wrong PIN.")
        return user

    def createaccount(self):
        try:
            info = {
                "name": input("Enter your name: "),
                "age": int(input("Enter your age: ")),
                "phone": int(input("Enter your contact number: ")),
                "email": input("Enter your email id: "),
                "pin": int(input("Enter your pin: ")),
                "accountNo.": Bank.__generate_account(),
                "balance": 0,
            }
        except ValueError:
            print("Invalid input. Age, phone and pin must be numbers.")
            return

        if info["age"] < 18 or len(str(info["pin"])) != 4:
            print("Bank account cannot be created (age must be 18+ and pin 4 digits).")
            return

        Bank.data.append(info)
        Bank.__update()
        print("Bank account created successfully....")
        for key, value in info.items():
            print(f"{key} : {value}")

    def DepositeMoney(self):
        user = self.__login()
        if user is None:
            return
        try:
            amount = int(input("Enter amount to deposit: "))
        except ValueError:
            print("Invalid amount.")
            return
        if amount <= 0 or amount > 10000:
            print("Amount must be between 1 and 10000.")
        else:
            user["balance"] += amount
            Bank.__update()
            print("Amount deposited successfully..")

    def WithdrawMoney(self):
        user = self.__login()
        if user is None:
            return
        try:
            amount = int(input("Enter amount to withdraw: "))
        except ValueError:
            print("Invalid amount.")
            return
        if amount <= 0:
            print("Invalid amount.")
        elif user["balance"] < amount:
            print("Insufficient balance")
        else:
            user["balance"] -= amount
            Bank.__update()
            print("Amount withdrawn successfully..")

    def Showdetails(self):
        user = self.__login()
        if user is None:
            return
        for key, value in user.items():
            print(f"{key} : {value}")

    def Deleteuser(self):
        user = self.__login()
        if user is None:
            return
        check = input("Do you really want to delete your account (Y/N): ")
        if check.lower() == "y":
            Bank.data.remove(user)
            Bank.__update()
            print("User deleted successfully")
        else:
            print("Cancelled")

    def updatedetail(self):
        user = self.__login()
        if user is None:
            return

        print("You cannot change your account number and balance.")
        print("Fill the details to change, or leave empty for no change.")

        name = input("Enter your new name: ")
        age = input("Enter your new age: ")
        email = input("Enter your updated email: ")
        pin = input("Enter your new pin: ")
        phone = input("Enter your contact no.: ")

        try:
            if name:
                user["name"] = name
            if age:
                user["age"] = int(age)
            if email:
                user["email"] = email
            if pin:
                if len(pin) != 4:
                    print("PIN must be 4 digits. PIN not changed.")
                else:
                    user["pin"] = int(pin)
            if phone:
                user["phone"] = int(phone)
        except ValueError:
            print("Invalid number entered. Some changes may not be applied.")

        Bank.__update()
        print("Details updated successfully..")


bank = Bank()

while True:
    print("\npress 1 for creating new bank account")
    print("press 2 for depositing amount in bank")
    print("press 3 for withdrawing amount")
    print("press 4 for show details")
    print("press 5 for updating records")
    print("press 6 for deleting account")
    print("press 0 to exit")

    try:
        choice = int(input("Enter your choice: "))
    except ValueError:
        print("Please enter a number.")
        continue

    if choice == 1:
        bank.createaccount()
    elif choice == 2:
        bank.DepositeMoney()
    elif choice == 3:
        bank.WithdrawMoney()
    elif choice == 4:
        bank.Showdetails()
    elif choice == 5:
        bank.updatedetail()
    elif choice == 6:
        bank.Deleteuser()
    elif choice == 0:
        print("Goodbye!")
        break
    else:
        print("Invalid choice.")

    
    

    
    
