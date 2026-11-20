
from knowledge.code_repair.languages.python import PythonRepairHandler
from knowledge.code_repair.models import RepairStatus


def test_valid_python_remains_unchanged():
    handler = PythonRepairHandler()

    code = "print('Hello, DevOrbit!')"

    result = handler.repair(code)

    assert result.status == RepairStatus.UNCHANGED
    assert result.repaired_code == code
    assert result.is_valid is True


def test_repairs_w3schools_inheritance_example():
    handler = PythonRepairHandler()

    code = """class Student(Person):
def __init__(self, fname, lname):
super().__init__(fname, lname)
self.graduationyear
= 2019"""

    result = handler.repair(code)

    assert result.status == RepairStatus.REPAIRED
    assert result.is_valid is True

    assert result.repaired_code == """class Student(Person):
    def __init__(self, fname, lname):
        super().__init__(fname, lname)
        self.graduationyear = 2019"""


def test_invalid_python_is_preserved_if_repair_fails():
    handler = PythonRepairHandler()

    code = "def broken("

    result = handler.repair(code)

    assert result.status == RepairStatus.FAILED
    assert result.repaired_code == code
    assert result.is_valid is False


def test_ambiguous_multiple_methods_are_not_silently_repaired():
    handler = PythonRepairHandler()

    code = """class Student:
def study(self):
print("Studying")
def sleep(self):
print("Sleeping")"""

    result = handler.repair(code)

    assert result.status == RepairStatus.FAILED
    assert result.repaired_code == code
    assert result.is_valid is False
    assert result.warnings


def test_repair_does_not_nest_top_level_object_creation():
    handler = PythonRepairHandler()

    code = """class Student(Person):
def __init__(self, fname, lname, year):
super().__init__(fname, lname)
self.graduationyear = year
x = Student("Mike", "Olsen", 2019)"""

    result = handler.repair(code)

    assert result.status == RepairStatus.FAILED
    assert result.repaired_code == code
    assert result.is_valid is False


def test_repair_preserves_existing_partial_indentation():
    handler = PythonRepairHandler()

    code = """class Student(Person):
    def __init__(self, fname, lname):
        super().__init__(fname, lname)
        self.graduationyear
= 2019"""

    result = handler.repair(code)

    assert result.status == RepairStatus.REPAIRED
    assert result.is_valid is True
    assert result.repaired_code == """class Student(Person):
    def __init__(self, fname, lname):
        super().__init__(fname, lname)
        self.graduationyear = 2019"""
