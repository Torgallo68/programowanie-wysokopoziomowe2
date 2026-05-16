class Book:

    def __init__(self, tytul, autor, kopie_dostepne):
        self._tytul = tytul
        self._autor = autor
        self._kopie_dostepne = kopie_dostepne
        self._kopie_max = kopie_dostepne

    @property
    def dostepnosc(self):
        return self._kopie_dostepne > 0
    
    @property
    def tytul(self):
        return self._tytul
    
    @property
    def autor(self):
        return self._autor

    def wypozycz(self):
        if not self.dostepnosc:
            raise ValueError(f"Brak egzemplarzy: {self.tytul}")
        self._kopie_dostepne -= 1

    def poprawny_tytul(self, tytul):
        return self.tytul.lower().strip() == tytul.lower().strip()

    def __str__(self):
        return f"{self.tytul} — {self.autor} (dostępne: {self._kopie_dostepne})"


class User:

    def __init__(self, login, password):
        self._login = login
        self._password = password

    @property
    def login(self):
        return self._login

    def authenticate(self, password):
        return self._password == password

    def menu(self):
        raise NotImplementedError("Klasy pochodne muszą zaimplementować menu()")


class Reader(User):

    def __init__(self, login, password):
        super().__init__(login, password)
        self._wypozyczone = []
        self._przedluzenia = []
        self._decyzje = []

    @property
    def wypozyczone(self):
        return list(self._wypozyczone)

    @property
    def przedluzenia(self):
        return list(self._przedluzenia)

    @property
    def decyzje(self):
        return list(self._decyzje)
    
    def dodaj_wypozyczenie(self, ksiazka):
        self._wypozyczone.append(ksiazka)

    def zglos_przedluzenie(self, tytul):
        self._przedluzenia.append(tytul)

    def usun_prosbe(self, tytul):
        if tytul in self._przedluzenia:
            self._przedluzenia.remove(tytul)

    def dodaj_decyzje(self, komunikat):
        self._decyzje.append(komunikat)

    def czy_wypozyczona(self, tytul):
        return any(k.poprawny_tytul(tytul) for k in self._wypozyczone)

    def prosba_oczekuje(self, tytul):
        return any(p.strip().lower() == tytul.strip().lower() for p in self._przedluzenia)

    def menu(self, library):
        print(f"\nMenu czytelnika ({self.login}):")
        print("  1. Wyswietl katalog książek")
        print("  2. Wypożycz")
        print("  3. Moje wypożyczenia")
        print("  4. Poproś o przedłużenie")
        print("  5. Decyzje w sprawie przedłużeń")
        print("  6. Wyloguj się")
        print("  7. Wyjście z programu\n")

        wybor = input("Wybierz opcję: ")

        if wybor == "1":
            library.wyswietl_katalog()

        elif wybor == "2":
            tytul = input("Podaj tytuł książki: ")
            if self.czy_wypozyczona(tytul):
                print(f"Nie możesz wypożyczyć kolejnego egzemplarza! Masz już książkę: '{tytul}' na swoim koncie.")
            else:
                library.wypozycz_ksiazke(self, tytul)

        elif wybor == "3":
            if self.wypozyczone:
                print("Twoje wypożyczenia:")
                for k in self.wypozyczone:
                    print(f"  - {k.tytul}")
            else:
                print("Nie masz żadnych wypożyczonych książek.")

        elif wybor == "4":
            tytul = input("Podaj tytuł książki: ")
            if self.czy_wypozyczona(tytul):
                if self.prosba_oczekuje(tytul):
                    print(f"Wniosek o przedłużenie książki '{tytul}' już czeka na decyzję bibliotekarza.")
                else:
                    self.zglos_przedluzenie(tytul)
                    print(f"Poprosiłeś o przedłużenie: {tytul}")
            else:
                print(f"Nie masz wypożyczonej książki: {tytul}")

        elif wybor == "5":
            if self.decyzje:
                print("Twoje decyzje w sprawie przedłużeń:")
                for d in self.decyzje:
                    print(f"  - {d}")
            else:
                print("Nie masz żadnych decyzji w sprawie przedłużeń.")
        
        elif wybor == "6":
            return "wylogowanie"
        elif wybor == "7":
            return "wyjscie"


class Librarian(User):

    def __init__(self, login, password):
        super().__init__(login, password)

    def menu(self, library):
        print(f"\nMenu bibliotekarza ({self.login}):")
        print("  1. Lista wszystkich wypożyczeń")
        print("  2. Prośby o przedłużenie")
        print("  3. Wyloguj się")
        print("  4. Wyjście z programu\n")

        wybor = input("Wybierz opcję: ")
        if wybor == "1":
            library.lista_wypozyczen()

        elif wybor == "2":
            library.prosby_o_przedluzenie()
        elif wybor == "3":
            return "wylogowanie"
        elif wybor == "4":
            return "wyjscie"

class Library:
    def __init__(self, uzytkownicy, ksiazki):
        self._uzytkownicy = uzytkownicy
        self._ksiazki = ksiazki

    def logowanie(self):
        max_proby = 3
        print("=== Logowanie do systemu ===")
        for proba in range(max_proby):
            print(f"Próba {proba + 1} z {max_proby}")
            login = input("Login: ")
            password = input("Hasło: ")
            for u in self._uzytkownicy:

                if u.login == login and u.authenticate(password):
                    print(f"Zalogowano jako {login}")
                    return u
            print("Niepoprawny login lub hasło")
        print("Przekroczono maksymalną liczbę prób logowania.")
        return "EXIT"

    def wyswietl_katalog(self):
        print("=== Katalog książek ===")
        for ksiazka in self._ksiazki:
            print(ksiazka)

    def wypozycz_ksiazke(self, Czytelnik, tytul):
        for ksiazka in self._ksiazki:
            if ksiazka.poprawny_tytul(tytul):
                if ksiazka.dostepnosc:
                    ksiazka.wypozycz()
                    Czytelnik.dodaj_wypozyczenie(ksiazka)
                    print(f"Wypożyczono: {ksiazka.tytul}")
                    return
                else:
                    print(f"Brak dostępnych egzemplarzy: {ksiazka.tytul}")
                    return
        print(f"Nie znaleziono książki: {tytul}")

    def lista_wypozyczen(self):
        print("=== Lista wszystkich wypożyczeń ===")
        for u in self._uzytkownicy:
            if isinstance(u, Reader) and u.wypozyczone:
                print(f"{u.login} wypożyczył:")
                for k in u.wypozyczone:
                    print(f"  - {k.tytul}")

    def prosby_o_przedluzenie(self):
        print("=== Prośby o przedłużenie ===")
        for u in self._uzytkownicy:
            if isinstance(u, Reader) and u.przedluzenia:
                for tytul in u.przedluzenia[:]:
                    decyzja = input(f"Przedłużenie dla {u.login} - {tytul} (A)kceptuj / (O)dmawiam: ").strip().upper()
                    if decyzja == "A":
                        u.dodaj_decyzje(f"Przedłużenie zaakceptowane: {tytul}")
                        print(f"Przedłużenie zaakceptowane dla {u.login} - {tytul}")
                        u.usun_prosbe(tytul)
                    elif decyzja == "O":
                        u.dodaj_decyzje(f"Przedłużenie odrzucone: {tytul}")
                        print(f"Przedłużenie odrzucone dla {u.login} - {tytul}")
                        u.usun_prosbe(tytul)
                    else:
                        print("Niepoprawna decyzja. Prośba pozostaje w kolejce.")
                

uzytkownicy = [
    Reader("anna", "anna"),
    Reader("tomasz", "tomasz"),
    Librarian("zofia", "zofia"),
]

ksiazki = [
    Book("Hobbit", "J.R.R. Tolkien", 3),
    Book("Lalka", "Bolesław Prus", 2),
    Book("Pan Tadeusz", "Adam Mickiewicz", 5),
    Book("Zbrodnia i kara", "Fiodor Dostojewski", 1),
    Book("Balladyna", "Juliusz Słowacki", 4)
]

def main():
    biblioteka = Library(uzytkownicy, ksiazki)
    print(" === Projekt Biblioteka - Tomasz Góraj ===")

    while True:
        uzytkownik = biblioteka.logowanie()
        if uzytkownik == "EXIT":
            print("Zakończenie programu.")
            break
        if uzytkownik:
            while True:
                wybor = uzytkownik.menu(biblioteka)

                if wybor == "wylogowanie":
                    print(f"Wylogowano: {uzytkownik.login}")
                    break
                elif wybor == "wyjscie":
                    print("Zakończenie programu.")
                    return


main()