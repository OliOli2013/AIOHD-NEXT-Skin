# Wdrożenie AIOHD NEXT Meridian Pulse

| Pole | Wartość |
| --- | --- |
| Repozytorium | `OliOli2013/AIOHD-NEXT-Skin` |
| Gałąź aktualizacji | `feature/meridian-pulse-5.1` |
| Gałąź docelowa | `main` |
| Pakiet | `enigma2-plugin-skins-aiohd-next` |
| Wersja i architektura | `5.1.0-r0`, `all` |
| Skin w selektorze | `AIOHD` |

## Odtworzenie paczki

Po scaleniu pobierz aktualną gałąź główną w czystym klonie repozytorium.

```sh
git fetch origin
git switch main
git pull --ff-only origin main
python3 -m unittest discover -s tests -v
python3 build.py
cd dist
sha256sum -c enigma2-plugin-skins-aiohd-next_5.1.0-r0_all.ipk.sha256
```

Gotowe IPK i suma SHA-256 są też w artefakcie **AIOHD-NEXT-IPK** po udanej kompilacji GitHub Actions. Instalację lokalną opisuje [README](README.md). Próby SAT, IPTV i aktualizacji z poprzedniej wersji opisuje [TESTING.md](TESTING.md).

## Publikacja po testach

Przed publikacją wydania sprawdź paczkę na odbiorniku. Do oficjalnego wydania dodaj IPK i odpowiadający mu plik SHA-256 z tej samej kompilacji. Jeśli udostępniasz wersję do szerszych testów, oznacz ją na GitHubie jako **pre-release**. Aktualizator w tunerze pomija takie wydania.
