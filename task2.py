from abc import ABC, abstractmethod
from datetime import datetime

class Report:
    def __init__(self,title,data):
        self.title=title
        self.data=data

    @classmethod
    def from_students(cls,students):
        data = []
        for student in students:
            data.append({
                "id":student.id,
                "name":student.name,
                "role":student.get_role(),
                "balance":student.wallet.balance,
                "borrowed_resources":[res.name for res in student.borrowed_resources]
            })
        return cls("Students Report",data)

    @classmethod
    def from_resources(cls,catalog):
        print(f"Total available resources: {len(catalog)}")
        data = [[res.name, res.availability] for res in catalog]
        return cls("Resources Report",data)

    @staticmethod
    def format_currency(amount):
        return f"${amount:.2f}"

    @staticmethod
    def total_items(items):
        return len(items)
    
    def display(self):
        print(f"-=-=-{self.title}-=-=-")
        if self.title == "Students Report":
            for d in self.data:
                balance = self.format_currency(d["balance"])
                resources = ", ".join(d['borrowed_resources']) if d['borrowed_resources'] else "None"
                print(f"ID:{d['id']} | Name:{d['name']} | Role:{d['role']} | Balance:{balance} | Borrowed:{resources}")
        else:
            for item in self.data:
                print(item)
    
    # def __str__(self):
    #     return f"{self.title} ({len(self.data)} items)"

    def __add__(self,other):
        if not isinstance(other,Report):
            raise TypeError("Can only add with another report")
        combined_data = self.data + other.data
        return Report(f"{self.title} + {other.title}", combined_data)

class AuditMixin:

    def __init__(self):
        self.audit_log=[]

    def log(self,action):
        timestamp=datetime.now()
        self.audit_log.append((timestamp,action))

class Person(ABC):
    def __init__(self,name):
        if not isinstance(name,str) or name == "":
            raise ValueError("Student name must be a proper string name")
        self.name=name

    @abstractmethod
    def get_role(self):
        pass

class Student(Person,AuditMixin):
    id_counter=0
    def __init__(self,name,balance=0):
        Person.__init__(self,name)
        AuditMixin.__init__(self)
        self.courses=[]
        self.borrowed_resources=[]
        self.wallet=Wallet(self,balance)
        Student.id_counter+=1
        self.id=Student.id_counter
        self.requested_resource=None

    def needs_resource(self):
        return self.requested_resource is not None

    def get_role(self):
        return "Student"

    def enroll(self,course):
        if course in self.courses:
            raise ValueError(f"You are already enrolled in {course.name}") 
        if not isinstance(course,Course):
            raise ValueError(f"{course.name} is not a course") 
        self.courses.append(course)
        self.log(f"{self.name} enrolled in {course.name} course")

    def borrow_request(self,resource,mentor,catalog):
        self.requested_resource=resource
        if mentor.review_request(self,resource):
            allocated=catalog.allocate(self,resource)
            if allocated is not None:
                self.borrowed_resources.append(allocated)
                self.requested_resource=None
                self.log(f"student: {self.name} {self.id} borrowed {resource.name} resource")

    def return_resource(self,resource,catalog):
        if resource in self.borrowed_resources:
            self.borrowed_resources.remove(resource)
            catalog.add_resource(resource)
            resource.availability="available"
            self.log(f"student: {self.name} {self.id} returned {resource.name} resource")

    def __eq__(self,other):
        if isinstance(other,Student):
            return self.id == other.id
        return False


class PremiumStudent(Student):
    def enroll(self,course,mentor):
        if not isinstance(course,Course):
            raise ValueError(f"{course} is not a course")
        if course in self.courses:
            raise ValueError(f"You are already enrolled in {course.name}")
        self.courses.append(course)
        self.log(f"student: {self.name} enrolled in {course.name} course")
        if mentor in Mentor.available_mentors:
            if not hasattr(self,"mentors"):
                self.mentors={}
            self.mentors[course]=mentor
            self.log(f"{self.name} registered {mentor.name} as his {course.name} course mentor")
        else:
            raise ValueError(f"{mentor.name} is not available")

    def borrow_request(self,resource,catalog):
        self.requested_resource=resource
        allocated=catalog.allocate(self,resource)
        if allocated is not None:
            self.borrowed_resources.append(allocated)
            self.requested_resource=None
            self.log(f"student: {self.name} {self.id} borrowed {resource.name} resource")

    def get_role(self):
        return "Premium Student"

class Mentor(Person,AuditMixin):
    available_mentors=[]

    def __init__(self,name):
        if not isinstance(name,str) or name == "":
            raise ValueError("Mentor name must be a proper string name")
        Person.__init__(self,name)
        AuditMixin.__init__(self)
        Mentor.available_mentors.append(self)

    def get_role(self):
        return 'Mentor'

    def review_request(self,student,resource):
        self.log(f"mentor :{self.name} approved {student.name}'s request to borrow {resource.name} resource")
        return True

class Course:
    course_max_limit = 20

    def __init__(self,name):
        if not isinstance(name,str) or name == "":
            raise ValueError("Course name must be a proper string name")
        self.name=name


class Resource:
    def __init__(self,name,type):
        if not isinstance(name,str) or name == "":
            raise ValueError("Resource name must be a proper string name")
        self.name=name
        self.availability="available"

class ResourceCatalog():
    def __init__(self):
        self._resources=[]

    def add_resource(self,resource):
        if isinstance(resource,Resource):
            self._resources.append(resource)

    def __len__(self):
        return len(self._resources)

    def __iter__(self):
        return iter(self._resources)

    def allocate(self,obj,requested_resource):
        if not hasattr(obj,"needs_resource"):
            raise TypeError("Object must implement needs_resource")
        if not hasattr(obj,"id"):
            raise TypeError("Object must have an id")
        if not obj.needs_resource():
            return None
        if not self._resources:
            raise ValueError("There are no resources available")
        for res in self._resources:
            if res.name == requested_resource.name:
                self._resources.remove(res)
                self.availability="unavailable"
                return res
        return None 

class Wallet(AuditMixin):
    def __init__(self,owner,balance):
        if balance <0 or not isinstance(balance,(float,int)):
            raise ValueError("Balance must be a positive number")
        AuditMixin.__init__(self)
        self._balance=balance
        self.owner=owner

    @property
    def balance(self):
        return self._balance

    @balance.setter
    def balance(self,value):
        if not isinstance(value, (int, float)):
            raise TypeError("Balance must be int or float")
        if value < 0:
            raise ValueError("Balance cannot be negative")
        self._balance = value

    @staticmethod
    def validate_amount(amount):
        if not isinstance(amount,(float,int)):
            raise TypeError("Amount must be int or float")
        if amount <=0:
            raise ValueError("Amount must be a greater than 0")
        

    def withdraw(self,amount):
        self.validate_amount(amount)
        if self.balance < amount:
            raise ValueError("Not enough balance")
        self.balance-=amount
        self.log(f"student {self.owner.name} withdrew {amount} new balance: {self.balance}")
        return f"{amount} withdrawn new balance: {self.balance}"

    def deposit(self,amount):
        self.validate_amount(amount)
        self.balance+=amount
        self.log(f"student {self.owner.name} deposited {amount} new balance: {self.balance}")
        return f"{amount} deposited new balance: {self.balance}"

    def transfer(self,target_wallet,amount):
        self.validate_amount(amount)
        if not isinstance(target_wallet,Wallet):
            raise TypeError("Target must be a valid wallet")
        if self.balance<amount:
            raise ValueError("Insufficient balance")
        self.balance-=amount
        self.log(f"student {self.owner.name} sent {amount} to student {target_wallet.owner.name} new balance: {self.balance}")
        target_wallet.balance+=amount
        target_wallet.log(f"student {target_wallet.owner.name} received {amount} from student {self.owner.name} new balance: {target_wallet.balance}")
        return f"{amount} transferred new balance: {self.balance}"


############################################################
def run_demo():
    mentor_alice = Mentor("Alice")

    python_course = Course("Python 101")
    data_course = Course("Data Science")
    ai_course = Course("AI Basics")

    book1 = Resource("Python Book", "Book")
    book2 = Resource("DS Book", "Book")
    laptop = Resource("Laptop", "Equipment")

    catalog = ResourceCatalog()
    catalog.add_resource(book1)
    catalog.add_resource(book2)
    catalog.add_resource(laptop)

    student1 = Student("Bob", balance=100)
    student2 = PremiumStudent("Eve", balance=200)

    student1.enroll(python_course)
    student2.enroll(data_course, mentor_alice)

    print("-=- Wallets Before Deposit/Transfer -=-")
    print(f"{student1.name} balance: {student1.wallet.balance}")
    print(f"{student2.name} balance: {student2.wallet.balance}")

    student1.wallet.deposit(50)
    student2.wallet.withdraw(30)
    student2.wallet.transfer(student1.wallet, 50)

    print("-=- Wallets After Deposit/Transfer -=-")
    print(f"{student1.name} balance: {student1.wallet.balance}")
    print(f"{student2.name} balance: {student2.wallet.balance}")

    print("-=- Resource Borrow -=-")
    student1.borrow_request(book1, mentor_alice, catalog)
    student2.borrow_request(laptop, catalog)

    r1=Report.from_resources(catalog)

    print("-=- Resource Return -=-")
    student1.return_resource(book1, catalog)
    student2.return_resource(laptop, catalog)

    student_report = Report.from_students([student1, student2])
    resource_report = Report.from_resources(catalog)

    combined_report = student_report + resource_report
    print("-=- Combined Report -=-")
    combined_report.display()

    print("-=- Audit Logs -=-")
    print(f"{student1.name} log:")
    for t, action in student1.audit_log:
        print(f"{t}: {action}")

    print(f"\n{student2.name} log:")
    for t, action in student2.audit_log:
        print(f"{t}: {action}")

    print(f"\n{mentor_alice.name} log:")
    for t, action in mentor_alice.audit_log:
        print(f"{t}: {action}")
run_demo()

