class Animal:
    kind = "animal"
    def __init__(self, name: str) -> None:
        self.name = name
    def speak(self) -> str:
        return "..."
    def intro(self) -> str:
        return f"{self.name} the {self.kind} says {self.speak()}"

class Dog(Animal):
    kind = "dog"
    def speak(self) -> str:
        return "woof"

class Puppy(Dog):
    def __init__(self, name: str, age: int) -> None:
        super().__init__(name)
        self.age = age
    def speak(self) -> str:
        return super().speak() + "!"

def loud(a: Animal) -> str:
    if isinstance(a, Puppy):
        return f"puppy {a.age}"
    return a.speak().upper()

def main() -> None:
    zoo: list[Animal] = [Animal("x"), Dog("rex"), Puppy("bit", 1)]
    for a in zoo:
        print(a.intro(), loud(a), isinstance(a, Dog), a.__class__.__name__)
    print(issubclass(Puppy, Animal), hasattr(zoo[2], "age"), getattr(zoo[1], "name"))

main()
