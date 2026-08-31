from enum import Enum
from abc import ABC, abstractmethod

class ItemStatus(Enum):
    AVAILABLE ="AVAILABLE"
    CHECKED_OUT ="CHECKED_OUT"
    LOST ="LOST"
    
ITEM_TYPES = {}

class LibraryItem(ABC):

    def __init__(self, title, status=ItemStatus.AVAILABLE):
        self.title = title
        self._status = status

    @classmethod
    def from_dict(cls, data):
        item_type = data.get("type")

        if item_type not in ITEM_TYPES:
            raise ValueError(f"Unknown item type: {item_type}")

        item_class = ITEM_TYPES[item_type]

        status = ItemStatus(data.get("status", "AVAILABLE"))

        return item_class.from_dict(data, status)

    @property
    def status(self):
        return self._status

    def __lt__(self, other):
        if not isinstance(other, LibraryItem):
            return NotImplemented

        return self.title.lower() < other.title.lower()

    def __repr__(self):
        return (
            f"{self.__class__.__name__}("
            f"title={self.title!r}, "
            f"status={self.status!r})"
        )

    def __str__(self):
        status_text = self.status.value.replace("_", " ").title()
        return f"{self.title} ({self.item_type()}) — {status_text}"

    @property
    @abstractmethod
    def loan_period(self):
        pass

    @abstractmethod
    def item_type(self):
        pass

    def checkout(self):
        if self._status == ItemStatus.CHECKED_OUT:
            raise ValueError(f"{self.title} is already checked out.")

        if self._status == ItemStatus.LOST:
            raise ValueError(f"{self.title} is lost and cannot be checked out.")

        self._status = ItemStatus.CHECKED_OUT

    def return_item(self):
        if self._status != ItemStatus.CHECKED_OUT:
            raise ValueError(f"{self.title} is not checked out.")

        self._status = ItemStatus.AVAILABLE

    def mark_lost(self):
        if self._status == ItemStatus.LOST:
            raise ValueError(f"{self.title} is already marked as lost.")

        self._status = ItemStatus.LOST

class Book(LibraryItem):

    def __init__(self, title, author, isbn, status=ItemStatus.AVAILABLE):
        super().__init__(title, status)
        self.author = author
        self.isbn = isbn

    @classmethod
    def from_dict(cls, data, status):
        return cls(
            data["title"],
            data["author"],
            data["isbn"],
            status
        )

    @property
    def loan_period(self):
        return 21

    def item_type(self):
        return "Book"

    @staticmethod
    def is_valid_isbn13(isbn):
        isbn = isbn.replace("-", "").replace(" ", "")

        if len(isbn) != 13 or not isbn.isdigit():
            return False

        total = 0

        for i, digit in enumerate(isbn):
            number = int(digit)

            if i % 2 == 0:
                total += number
            else:
                total += number * 3

        return total % 10 == 0
class DVD(LibraryItem):

    def __init__(self, title, director, status=ItemStatus.AVAILABLE):
        super().__init__(title, status)
        self.director = director

    @classmethod
    def from_dict(cls, data, status):
        return cls(
            data["title"],
            data["director"],
            status
        )
    @classmethod
    def from_dict(cls, data, status):
        return cls(
            data["title"],
            data["director"],
            status
        )
    @property
    def loan_period(self):
        return 5

    def item_type(self):
        return "DVD"

class Magazine(LibraryItem):

    def __init__(self, title, issue, status=ItemStatus.AVAILABLE):
        super().__init__(title, status)
        self.issue = issue

    @classmethod
    def from_dict(cls, data, status):
        return cls(
            data["title"],
            data["issue"],
            status
        )
    @classmethod
    def from_dict(cls, data, status):
        return cls(
            data["title"],
            data["issue"],
            status
        )
    @property
    def loan_period(self):
        return 14

    def item_type(self):
        return "Magazine"

ITEM_TYPES = {
    "Book": Book,
    "DVD": DVD,
    "Magazine": Magazine
}
class Database:
    def __init__(self, filename="database.txt"):
        self.filename = filename

    def load(self):
        items = []

        try:
            with open(self.filename, "r") as file:
                for line in file:
                    line = line.strip()

                    if not line:
                        continue

                    data = {}

                    for pair in line.split("|"):
                        key, value = pair.split("=", 1)
                        data[key] = value

                    item = LibraryItem.from_dict(data)
                    items.append(item)

        except FileNotFoundError:
            return []

        return items
    
    def save(self, items):
        with open(self.filename, "w") as file:
            for item in items:
                data = {
                    "type": item.item_type(),
                    "title": item.title,
                    "status": item.status.value
                }

                if isinstance(item, Book):
                    data["author"] = item.author
                    data["isbn"] = item.isbn

                elif isinstance(item, DVD):
                    data["director"] = item.director

                elif isinstance(item, Magazine):
                    data["issue"] = item.issue

                line = "|".join(f"{key}={value}" for key, value in data.items())

                file.write(line + "\n")

class Library:

    def __init__(self, database=None):
        self.items = []
        self.database = database

    def load_from_database(self):
        if self.database is None:
            raise ValueError("No database provided.")
        self.items = self.database.load()   

    def save_to_database(self):
        if self.database is None:
            raise ValueError("No database provided.")

        self.database.save(self.items)

                 
    def add_item(self, item):
        self.items.append(item)

    def checkout(self, title):
        item = self.find_by_title(title)

        if item is None:
            raise ValueError(f"No item found with title '{title}'.")

        item.checkout()

    def return_item(self, title):
        item = self.find_by_title(title)

        if item is None:
            raise ValueError(f"No item found with title '{title}'.")

        item.return_item()

    def find_by_title(self, title):
        for item in self.items:
            if item.title.lower() == title.lower():
                return item

        return None

    def list_available(self):
        return [
            item for item in self.items
            if item.status == ItemStatus.AVAILABLE
        ]

