import pytest



def test_1():
    assert 3==3
    assert 3 != 1

def test_2():
    assert isinstance("this is a string",str)
    assert not isinstance("10",int)

def test_3():
    validated = True
    assert validated is True
    assert ("hello" == "world") is False

def test_4():
    assert type ("Hello" is str)
    assert type ("world" is not int)

def test_5():
    assert 7 > 3

def test_6():
    num_list = [1,2,3,4,5]
    assert  1 in num_list
    assert 7 not in num_list

class Student:
    def __init__(self, first_name:str, last_name:str, major:str, year:int):
        self.first_name = first_name
        self.last_name = last_name
        self.major = major
        self.year = year

@pytest.fixture
def default_employee():
    return Student("John", "Doe", "Computer Science", 2)

def test_person_initialization(default_employee):
    assert default_employee.first_name == "John"
    assert default_employee.last_name == "Doe"
    assert default_employee.major == "Computer Science"
    assert default_employee.year == 2