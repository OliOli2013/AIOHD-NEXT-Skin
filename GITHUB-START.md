# Wdrożenie AIOHD NEXT Meridian

| Pole | Wartość |
| --- | --- |
| Repozytorium | `OliOli2013/AIOHD-NEXT-Skin` |
| Gałąź aktualizacji | `feature/aiohd-next-5-meridian` |
| Gałąź docelowa | `main` |
| Pakiet | `enigma2-plugin-skins-aiohd-next` |
| Wersja i architektura | `5.0.0-r0`, `all` |
| Skin w selektorze | `AIOHD` |

## Odtworzenie paczki

W klonie repozytorium wykonaj poniższe polecenia. W GitKraken możesz również wybrać gałąź aktualizacji po użyciu **Fetch**.

```sh
git fetch origin
git switch feature/aiohd-next-5-meridian
python3 -m unittest discover -s tests -v
python3 build.py
cd dist
sha256sum -c enigma2-plugin-skins-aiohd-next_5.0.0-r0_all.ipk.sha256
```

Gotowe IPK i suma SHA-256 są też w artefakcie **AIOHD-NEXT-IPK** po udanej kompilacji GitHub Actions. Instalację lokalną opisuje [README](README.md). Próby SAT, IPTV i aktualizacji z poprzedniej wersji opisuje [TESTING.md](TESTING.md).

## Publikacja po testach

Po sprawdzeniu paczki na odbiorniku zmiany można scalić do `main`. Do oficjalnego wydania dodaj IPK i odpowiadający mu plik SHA-256 z tej samej kompilacji. Jeśli udostępniasz wersję do szerszych testów, oznacz ją na GitHubie jako **pre-release**. Aktualizator w tunerze pomija takie wydania.
