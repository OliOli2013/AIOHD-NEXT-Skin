# AIOHD NEXT 5.1 Meridian Pulse

[Wydanie 5.0.0-r0 · 11.12.2026](https://aio-iptv-projekt.pages.dev/skin-aiohd-next) · [Archiwum dokumentacji](docs/archive/README.md)

**5.1.0-r0 Meridian Pulse** z 12.12.2026 jest przeznaczona do testów. [Pobierz stabilne 5.0.0-r0](https://aio-iptv-projekt.pages.dev/skin-aiohd-next).

Skórka Full HD 1920 × 1080 dla Enigma2 na OpenATV. Wersja do testów na odbiorniku **5.1.0-r0**.

[English](README.en.md) · [Historia zmian](CHANGELOG.md) · [Testy](TESTING.md) · [Instalacja](#instalacja-na-tunerze)

## Wybierz widok kanałów

Włącz skórkę **AIOHD**, zrestartuj GUI i otwórz **Wtyczki → AIOHD NEXT — Style → Widok kanałów**. Wybierz widok, zapisz zielonym przyciskiem i zrestartuj GUI po zakończeniu nagrań. Instalacja zachowuje dotychczasowy wybór. W razie potrzeby wybierz **Starszy tryb OpenATV**.

**Orbit** daje dziewięć kafli. Po prawej widzisz źródło usługi, opis, czas do końca i maksymalnie cztery kolejne audycje. Wybór bukietu pozostaje pionową listą.

![Orbit z przykładowym bukietem](docs/orbit.webp)

**Pulse** pokazuje siedem kanałów. Każdy wiersz ma miejsce na obecny i kolejny program. Po prawej zostaje podgląd TV.

![Lista Pulse z podglądem TV](docs/pulse.webp)

Oba widoki korzystają z szablonów OpenATV. W opcji **Pikony na liście** ustawienie **Według widoku** włącza logo i typ usługi przy wyborze Pulse lub Orbit. Możesz też wybrać same logotypy, same ikony typu lub wyłączyć obie grupy. Jeśli lista nie ma logo stacji, skórka używa lokalnej pikony źródła. Nie pobiera logotypów przez internet. Źródło ustalane jest z referencji usługi. Przy nietypowych wpisach IPTV wynik zależy od danych zapisanych w bukiecie.

Na obrazie bez obsługi tych szablonów dodatkowe opcje w Style są ukryte. W natywnych ustawieniach listy OpenATV odpowiednie pary ekranu i szablonu to **AIOHD · TV + Pulse** oraz **AIOHD · Focus + Orbit**. Rozmiary czcionki z wtyczki dotyczą list klasycznych.

## Live Center

Otwórz **Rozszerzenia → AIOHD NEXT — Live Center**. Wykresy obejmują ostatnie 120 sekund od otwarcia. Pierwsze wartości CPU i transferu pojawią się po drugim pomiarze. Próbki powstają co 2 sekundy, wyłącznie w widocznym oknie. Historia pozostaje w pamięci. Przycisk **OK** odświeża program, **EXIT** zamyka okno.

![Live Center z przykładowymi danymi](docs/live-center.webp)

- Górny wykres przedstawia SNR i AGC w procentach. BER to osobny odczyt z tunera. Bez SNR i AGC wyświetlane są CPU i RAM. Zmiana źródła rozpoczyna nową historię górnego wykresu.
- RX oznacza odbiór, TX wysyłanie w Mb/s. Wartości obejmują ruch z interfejsów odbiornika poza pętlą lokalną. Przy VPN i mostach część ruchu może być liczona dwukrotnie. Do pomiaru przepływności pojedynczego strumienia potrzebny jest osobny licznik.
- Wskaźniki pokazują obciążenie CPU, wykorzystanie RAM i zajętość głównego systemu plików. Kreska oznacza brak pomiaru.

Ilustracje powstały na podstawie układów XML, czcionek i grafik skórki. Kanały, logotypy stacji, EPG i wartości pomiarów to przykłady. Wygląd na tunerze wymaga potwierdzenia.

## Co zobaczysz na ekranie

- **Podczas oglądania** pasek pokazuje duży tytuł audycji, czas do końca i następną pozycję. Picon i numer kanału są po lewej. Zegar, pogoda i parametry odbioru mają osobną kolumnę. Tryb InfoBar Lite ogranicza widok do najważniejszych danych.
- **W menu** nadal widać, co gra w tle. Karta z bieżącą audycją i opisem zaznaczonej funkcji sąsiaduje z listą obsługiwaną pilotem.
- **Na klasycznej liście kanałów** podgląd 16:9 ma 528 × 297 px. Pod nim mieszczą się opis audycji i cztery następne emisje. Rozmiary standardowy, duży i bardzo duży dają 18, 15 i 14 wierszy listy. W trybie dwuliniowym jest ich 10, 9 i 8. Siatka ma własny układ kafelków.
- **W EPG** zmiana zaznaczenia w przewodniku jednej stacji aktualizuje kartę audycji. Graficzny EPG ma wspólny układ z wariantem z podglądem TV. Drugie INFO otwiera pełny opis i dalszy program.
- **W ustawieniach wyglądu** znajdziesz dziesięć akcentów oraz powierzchnie Studio, OLED Black i Cinema Glass. Świeża instalacja otwiera się w kolorze Meridian. Przy aktualizacji z 4.0 lub 5.0 instalator odtwarza poprzedni akcent i powierzchnię. Wtyczka nadal obsługuje pogodę, a Live Center pokazuje stan tunera.
- Motyw orbitalny tworzą małe lokalne grafiki. Tytuły korzystają z dołączonej czcionki DejaVu Serif z polskimi znakami.

## Instalacja na tunerze

Użyj obrazu OpenATV z menedżerem `opkg`. Zależności pakietu to `enigma2`, `enigma2-plugin-skins-metrix-atv` i `python3-core`. Jeśli MetrixATV nie jest zainstalowany, `opkg` musi mieć dostęp do właściwego feedu obrazu. Przed aktualizacją zrób kopię ustawień i poczekaj na zakończenie trwających nagrań.

1. Skopiuj IPK do `/tmp` przez SFTP lub FTP.
2. W terminalu tunera uruchom poniższe polecenie.

```sh
opkg install /tmp/enigma2-plugin-skins-aiohd-next_5.1.0-r0_all.ipk
```

3. W selektorze skórek wybierz **AIOHD** i zrestartuj interfejs graficzny. Jeśli AIOHD był już aktywny, wystarczy restart GUI.
4. Wygląd zmienisz w **Wtyczki → AIOHD NEXT — Style**. Jeśli po aktualizacji z 4.0 lub 5.0 chcesz kolor z powyższej ilustracji, wybierz **Meridian** i **Studio**, zapisz i zrestartuj GUI.

Aby wrócić do poprzedniego wyglądu, wybierz **MetrixHD** w selektorze i zrestartuj GUI. Poprzednie paczki są w [wydaniach GitHub](https://github.com/OliOli2013/AIOHD-NEXT-Skin/releases).

## Budowanie paczki

```sh
python3 -m unittest discover -s tests -v
python3 build.py
cd dist
sha256sum -c enigma2-plugin-skins-aiohd-next_5.1.0-r0_all.ipk.sha256
```

Wynikiem są IPK i plik SHA-256 w katalogu `dist/`. Ten sam proces działa w GitHub Actions. Aktualizator w tunerze śledzi oficjalne GitHub Releases. Wersję testową z repozytorium zainstaluj z lokalnej paczki IPK.

Modyfikacje AIOHD NEXT przygotował Paweł Pawełek. Baza MetrixHD jest dziełem iMaxxx i zespołu OpenATV. Projekt jest przeznaczony dla OpenATV zgodnie z licencją bazy. [Licencja i autorzy](LICENSE)
