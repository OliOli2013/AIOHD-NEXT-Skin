# AIOHD NEXT 5.0 Meridian

Skórka Full HD 1920 × 1080 dla Enigma2 na OpenATV. Wersja do testów na odbiorniku **5.0.0-r0**.

![Menu Meridian z przykładową audycją i wybraną pozycją](root/usr/share/enigma2/AIOHD/preview.png)

Podgląd menu z przykładowymi danymi. [English](README.en.md) · [Historia zmian](CHANGELOG.md) · [Testy](TESTING.md)

## Co zobaczysz na ekranie

- **Podczas oglądania** pasek pokazuje duży tytuł audycji, czas do końca i następną pozycję. Picon i numer kanału są po lewej. Zegar, pogoda i parametry odbioru mają osobną kolumnę. Tryb InfoBar Lite ogranicza widok do najważniejszych danych.
- **W menu** nadal widać, co gra w tle. Karta z bieżącą audycją i opisem zaznaczonej funkcji sąsiaduje z listą obsługiwaną pilotem.
- **Na liście kanałów** podgląd 16:9 ma 528 × 297 px. Pod nim mieszczą się opis audycji i cztery następne emisje. Rozmiary standardowy, duży i bardzo duży dają 18, 15 i 14 wierszy listy. W trybie dwuliniowym jest ich 10, 9 i 8. Siatka ma własny układ kafelków.
- **W EPG** zmiana zaznaczenia w przewodniku jednej stacji aktualizuje kartę audycji. Graficzny EPG ma wspólny układ z wariantem z podglądem TV. Drugie INFO otwiera pełny opis i dalszy program.
- **W ustawieniach wyglądu** znajdziesz dziesięć akcentów oraz powierzchnie Studio, OLED Black i Cinema Glass. Świeża instalacja otwiera się w kolorze Meridian. Przy aktualizacji z 4.0 instalator odtwarza poprzedni akcent i powierzchnię. Wtyczka nadal obsługuje pogodę, a Live Center pokazuje stan tunera.
- Motyw orbitalny tworzą małe lokalne grafiki. Tytuły korzystają z dołączonej czcionki DejaVu Serif z polskimi znakami.

## Instalacja na tunerze

Użyj obrazu OpenATV z menedżerem `opkg`. Zależności pakietu to `enigma2`, `enigma2-plugin-skins-metrix-atv` i `python3-core`. Jeśli MetrixATV nie jest zainstalowany, `opkg` musi mieć dostęp do właściwego feedu obrazu. Przed aktualizacją zrób kopię ustawień i poczekaj na zakończenie trwających nagrań.

1. Skopiuj IPK do `/tmp` przez SFTP lub FTP.
2. W terminalu tunera uruchom poniższe polecenie.

```sh
opkg install /tmp/enigma2-plugin-skins-aiohd-next_5.0.0-r0_all.ipk
```

3. W selektorze skórek wybierz **AIOHD** i zrestartuj interfejs graficzny. Jeśli AIOHD był już aktywny, wystarczy restart GUI.
4. Wygląd zmienisz w **Wtyczki → AIOHD NEXT — Style**. Jeśli po aktualizacji z 4.0 chcesz kolor z powyższej ilustracji, wybierz **Meridian** i **Studio**, zapisz i zrestartuj GUI.

Aby wrócić do poprzedniego wyglądu, wybierz **MetrixHD** w selektorze i zrestartuj GUI. [Wydanie 4.0.0](https://github.com/OliOli2013/AIOHD-NEXT-Skin/releases/tag/4.0.0) zawiera poprzednią wersję AIOHD.

## Budowanie paczki

```sh
python3 -m unittest discover -s tests -v
python3 build.py
cd dist
sha256sum -c enigma2-plugin-skins-aiohd-next_5.0.0-r0_all.ipk.sha256
```

Wynikiem są IPK i plik SHA-256 w katalogu `dist/`. Ten sam proces działa w GitHub Actions. Aktualizator w tunerze śledzi oficjalne GitHub Releases. Gałąź roboczą instaluje się z lokalnej paczki.

Modyfikacje AIOHD NEXT przygotował Paweł Pawełek. Baza MetrixHD jest dziełem iMaxxx i zespołu OpenATV. Projekt jest przeznaczony dla OpenATV zgodnie z licencją bazy. [Licencja i autorzy](LICENSE)
