from collections import UserDict
from datetime import date, datetime, timedelta
from typing import Optional
import pickle

class Field:
    def __init__(self, value: str) -> None:
        self.value: str = value

    def __str__(self) -> str:
        return str(self.value)
    
class Name(Field):
    def __init__(self, value: str) -> None:
        if not value or not str(value).strip():
            raise ValueError("Name cannot be empty.")
        super().__init__(str(value).strip())

class Phone(Field):
    def __init__(self, value: str) -> None:
        validated = self._validate(value)
        super().__init__(validated)

    def _validate(self, value: str) -> str:
        if not isinstance(value, str):
            raise ValueError("Phone number must be provided as a string.")
        digits = value.strip()
        if not (digits.isdigit() and len(digits) == 10):
            raise ValueError("Phone number must contain exactly 10 digits.")
        return digits
    
class Birthday(Field):
    def __init__(self, value: str) -> None:
        try:
            # Convert string to datetime object and validate format
            self.value: date = datetime.strptime(value, "%d.%m.%Y").date()
            if self.value > datetime.now().date():
                raise ValueError("Birthday cannot be in the future")
        except ValueError as e:
            if "future" in str(e):
                raise e
            raise ValueError("Invalid date format. Use DD.MM.YYYY")

    def __str__(self) -> str:
        return self.value.strftime("%d.%m.%Y")

class Record:
    def __init__(self, name: str) -> None:
        self.name: Name = Name(name)
        self.phones: list[Phone] = []
        self.birthday: Optional[Birthday] = None

    def add_phone(self, phone: str) -> None:
        self.phones.append(Phone(phone))

    def remove_phone(self, phone: str) -> None:
        phone_obj = self.find_phone(phone)
        if not phone_obj:
            raise ValueError("Phone number not found.")
        self.phones.remove(phone_obj)

    def edit_phone(self, old_phone: str, new_phone: str) -> None:
        phone_obj = self.find_phone(old_phone)
        if not phone_obj:
            raise ValueError("Phone number to edit not found.")
        phone_obj.value = phone_obj._validate(new_phone)

    def find_phone(self, phone: str) -> Optional[Phone]:
        return next((p for p in self.phones if p.value == phone), None)
    
    def add_birthday(self, birthday: str) -> str:
        self.birthday = Birthday(birthday)
        return "Birthday added."

    def __str__(self) -> str:
        phones_str = "; ".join(p.value for p in self.phones)
        return f"Contact name: {self.name.value}, phones: {phones_str}"

class AddressBook(UserDict):
    def add_record(self, record: Record) -> None:
        self.data[record.name.value] = record

    def find(self, name: str) -> Optional[Record]:
        return self.data.get(name)

    def delete(self, name: str) -> None:
        if name in self.data:
            del self.data[name]

    def get_upcoming_birthdays(self, days: int = 7) -> list[dict[str, str]]:
        today = date.today()
        upcoming_birthdays: list[dict[str, str]] = []

        for record in self.data.values():
            if not record.birthday:
                continue

            birthday_date = record.birthday.value
            birthday_this_year = birthday_date.replace(year=today.year)

            if birthday_this_year < today:
                birthday_this_year = birthday_this_year.replace(year=today.year + 1)

            delta_days = (birthday_this_year - today).days

            if 0 <= delta_days <= days:
                congratulation_date = birthday_this_year

                if congratulation_date.weekday() >= 5:
                    days_to_add = 7 - congratulation_date.weekday()
                    congratulation_date += timedelta(days=days_to_add)

                upcoming_birthdays.append({
                    "name": record.name.value,
                    "congratulation_date": congratulation_date.strftime("%Y.%m.%d")
                })

        return upcoming_birthdays

def save_data(book: AddressBook, filename: str = "addressbook.pkl") -> None:
    with open(filename, "wb") as f:
        pickle.dump(book, f)

def load_data(filename: str = "addressbook.pkl") -> AddressBook:
    try:
        with open(filename, "rb") as f:
            return pickle.load(f)
    except FileNotFoundError:
        # Повернення нової адресної книги, якщо файл не знайдено
        return AddressBook()

def main() -> None:
    # Завантаження даних при запуску
    book = load_data()

    print("Адресна книга завантажена.")
    print(f"Кількість контактів: {len(book.data)}\n")

    # Виведення всіх існуючих записів у книзі
    if book.data:
        print("Існуючі контакти:")
        for name, record in book.data.items():
            print(record)
        print()

    # Створення запису для John (якщо його ще немає)
    if not book.find("John"):
        john_record = Record("John")
        john_record.add_phone("1234567890")
        john_record.add_phone("5555555555")
        book.add_record(john_record)
        print("Додано контакт: John")

    # Створення та додавання нового запису для Jane (якщо її ще немає)
    if not book.find("Jane"):
        jane_record = Record("Jane")
        jane_record.add_phone("9876543210")
        jane_record.add_birthday("04.11.1992")
        book.add_record(jane_record)
        print("Додано контакт: Jane")

    print("\nВсі записи у книзі:")
    for name, record in book.data.items():
        print(record)

    # Знаходження та редагування телефону для John
    john = book.find("John")
    if john:
        try:
            john.edit_phone("1234567890", "1112223333")
            print(f"\nОновлено телефон для John")
        except ValueError:
            print(f"\nТелефон для John вже оновлено раніше")
        
        print(john)  # Виведення: Contact name: John, phones: 1112223333; 5555555555

        # Пошук конкретного телефону у записі John
        found_phone = john.find_phone("5555555555")
        if found_phone:
            print(f"{john.name}: {found_phone}")

    # Демонстрація найближчих днів народжень
    upcoming = book.get_upcoming_birthdays()
    if upcoming:
        print(f"\nНайближчі дні народження: {upcoming}")

    # Збереження даних перед виходом
    save_data(book)
    print("\nАдресна книга збережена у файл addressbook.pkl")

if __name__ == "__main__":
    main()
