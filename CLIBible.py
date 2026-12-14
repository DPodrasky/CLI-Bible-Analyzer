import os
import json
import difflib

BIBLE_BOOKS = [
    "genesis", "exodus", "leviticus", "numbers", "deuteronomy", "joshua", "judges",
    "ruth", "1samuel", "2samuel", "1kings", "2kings", "1chronicles", "2chronicles",
    "ezra", "nehemiah", "esther", "job", "psalms", "proverbs", "ecclesiastes",
    "songofsolomon", "isaiah", "jeremiah", "lamentations", "ezekiel", "daniel",
    "hosea", "joel", "amos", "obadiah", "jonah", "micah", "nahum", "habakkuk",
    "zephaniah", "haggai", "zechariah", "malachi", "matthew", "mark", "luke",
    "john", "acts", "romans", "1corinthians", "2corinthians", "galatians",
    "ephesians", "philippians", "colossians", "1thessalonians", "2thessalonians",
    "1timothy", "2timothy", "titus", "philemon", "hebrews", "james", "1peter",
    "2peter", "1john", "2john", "3john", "jude", "revelation"
]

class Bible:
    def __init__(self, filename="en-asv.json"):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        full_path = os.path.join(base_dir, filename)
        with open(full_path, "r", encoding="utf-8") as f:
            self.verses = json.load(f)

        # Sort canonically by book order, then numerically by chapter and verse
        self.verses.sort(key=lambda v: (
            BIBLE_BOOKS.index(v["book"]) if v["book"] in BIBLE_BOOKS else 999,
            int(v["chapter"]),
            int(v["verse"])
        ))

    def get_chapter(self, book, chapter):
        return [
            v for v in self.verses
            if v["book"] == book and v["chapter"] == str(chapter)
        ]

    def get_verse(self, book, chapter, verse):
        for v in self.verses:
            if v["book"] == book and v["chapter"] == str(chapter) and v["verse"] == str(verse):
                return v
        return None

    def search(self, query):
        query_lower = query.lower()
        exact = []
        close = []
        query_words = query_lower.split()
        window_size = len(query_words)

        for entry in self.verses:
            text_lower = entry["text"].lower()
            if query_lower in text_lower:
                exact.append(entry)
            else:
                verse_words = text_lower.split()
                if len(verse_words) >= window_size:
                    best_ratio = max(
                        difflib.SequenceMatcher(
                            None, query_lower, " ".join(verse_words[i:i + window_size])
                        ).ratio()
                        for i in range(len(verse_words) - window_size + 1)
                    )
                    if best_ratio >= 0.75:
                        close.append((best_ratio, entry))

        close.sort(key=lambda x: x[0], reverse=True)
        return exact, [item[1] for item in close[:10]]


def formatBookTitle(raw_book):
    if raw_book == "songofsolomon":
        return "Song of Solomon"
    if raw_book[0].isdigit():
        return f"{raw_book[0]} {raw_book[1:].strip().capitalize()}"
    return raw_book.capitalize()


def getUserInput():
    print("\nPlease enter the details of the Bible passage you want to read.")
    book = input("Enter the book: ").strip().lower().replace(" ", "").replace("-", "")
    chapter = input("Enter the chapter: ").strip()
    verse = input("Enter the verse (or leave blank for the whole chapter): ").strip()
    if verse == "":
        verse = None
    return book, chapter, verse


def checkMisspelling(book, chapter, verse, bible):
    matches = difflib.get_close_matches(book, BIBLE_BOOKS, n=1, cutoff=0.5)
    if matches:
        suggestion = formatBookTitle(matches[0])
        confirm = input(f"Did you mean '{suggestion}'? (y/n): ").strip().lower()
        if confirm == "y":
            outputPassage(matches[0], chapter, verse, bible)
            return True
    return False


def outputPassage(book, chapter, verse, bible):
    if book not in BIBLE_BOOKS:
        if checkMisspelling(book, chapter, verse, bible):
            return
        print("Book not found. Please check your spelling.")
        return

    book_title = formatBookTitle(book)

    if verse is None:
        verses = bible.get_chapter(book, chapter)
        if not verses:
            print("Chapter not found.")
            return
        print(f"\n{book_title} — Chapter {chapter}\n")
        for v in verses:
            print(f"{v['verse']}: \n{v['text']}")
    else:
        v = bible.get_verse(book, chapter, verse)
        if not v:
            print("Verse not found in this chapter.")
            return
        print(f"\n{book_title} {chapter}: {verse}")
        print(v["text"])


def searchBible(searchTerm, bible):
    if not searchTerm:
        print("Please enter a valid word or phrase.")
        return

    exact, close = bible.search(searchTerm)

    if exact:
        print(f"\nFound {len(exact)} exact match(es) for '{searchTerm}':\n")
        for v in exact:
            print(f"{formatBookTitle(v['book'])} {v['chapter']}:{v['verse']} — {v['text']}\n")
    elif close:
        print(f"\nNo exact matches found. Top close matches for '{searchTerm}':\n")
        for v in close:
            print(f"{formatBookTitle(v['book'])} {v['chapter']}:{v['verse']} — {v['text']}\n")
    else:
        print(f"\nNo exact or close matches found for '{searchTerm}'.")


def mainMenu():
    bible = Bible("en-asv.json")

    while True:
        print("\n--- Welcome to the CLI Bible! ---")
        print("1: Read from the Bible")
        print("2: Search for a word or phrase in the Bible")
        print("3: Exit")
        choice = input("Select an option: ").strip()

        if choice == "1":
            while True:
                book, chapter, verse = getUserInput()
                outputPassage(book, chapter, verse, bible)
                again = input("\nDo you want to read another passage? (y/n): ").strip().lower()
                if again != "y":
                    break
        elif choice == "2":
            searchTerm = input("Enter the word or phrase to search for: ").strip()
            searchBible(searchTerm, bible)
        elif choice == "3":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    mainMenu()