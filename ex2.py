class BankAccount:

    @classmethod
    def from_string(cls,data_str):
        data_list=data_str.split()
        if len(data_list)<3:
            raise ValueError("input string must have 3 elements without the transaction history")
        return cls(data_list[0],float(data_list[1]),None,data_list[2])#0)accountname#1)balance2)pincode

    @staticmethod
    def validate_amount(amount):
        if not isinstance(amount,(int,float)) or amount<=0:
            return False
        else:
            return True

    def __init__(self,account_holder,balance,transaction_history=None,pin_code=None):
        if not isinstance(balance,(int,float)) or balance < 0:
            raise ValueError("Balance should be numeric and positive")
        if not (isinstance(pin_code,str) and pin_code.isdigit() and len(pin_code)==4):
            raise ValueError("PIN must be 4 digit string")
        self.account_holder=account_holder
        self.balance=balance
        if transaction_history is not None:
            self._transaction_history=transaction_history.copy()
        else:
            self._transaction_history=[]
        self.__pin_code=pin_code

    def deposit(self,amount):
        if self.validate_amount(amount):
            self.balance+=amount
            self._transaction_history.append(amount)
        else:
            raise ValueError(f"deposit failed: Invalid value {amount}")

    def withdraw(self,amount,pin_code):
        if not self.validate_amount(amount):
            raise ValueError(f"withdrawal failed: Invalid value {amount}")
        if pin_code != self.__pin_code:
            raise ValueError("withdrawal failed: Incorrect PIN")
        if amount > self.balance:
            raise ValueError("withdrawal failed: Insufficient balance")
        
        self.balance -= amount
        self._transaction_history.append(-amount)

    def show_balance(self,pin_code):
        if pin_code==self.__pin_code:
            return self.balance
        else:
            raise ValueError(f"Incorrect PIN")

    def show_transactions(self):
        return self._transaction_history.copy()
try:
    acc1=BankAccount("Bassel",0.94,None,"1234")
    acc2=acc1.from_string("Abd 0.99 4321")
except ValueError as e:
    print(e)

acc1.withdraw(0.01,"1234")
acc2.deposit(0.01)
try:
    print(acc1.__pin_code)
except AttributeError as e:
    print(e)