# CSM Mobile

Neoficiální Android appka, která na telefonu spustí **originální Czech Soccer Manager 27** nebo **CSM 25.2**. Na úvodní obrazovce si vybereš verzi; obě můžou být nainstalované vedle sebe.

## ⬇️ Stáhnout

**[CSM-Mobile.apk – nejnovější verze](https://github.com/zaoo-star/CSM25-Mobile/releases/download/latest/CSM-Mobile.apk)**

Potřebuješ telefon s Androidem 8 nebo novějším a 64bit procesorem (ARM64, to má skoro každý telefon z posledních let), zhruba 2 GB volného místa a internet na první spuštění.

## Instalace

1. Stáhni `CSM-Mobile.apk` a otevři ho.
2. Vyskočí **Google Play Protect** s hláškou „Nebezpečná aplikace byla zablokována / vytvořena pro starší verzi Androidu“.
   Klikni na menší text **„Přesto nainstalovat“** (ne na „Rozumím“).
   *Proč:* appka spouští Windows hru přes Wine a Android to dovolí jen appkám, které cílí na Android 9. Stejně to má Winlator i Termux.
3. **CSM 27:** klikni na **SPUSTIT CSM 27**. Appka si sama zjistí na csmweb.net odkaz na oficiální instalačku (transfer.it), stáhne ji (392 MB), ověří a nainstaluje. Instalace 40 tisíc souborů běží s okýnkem průběhu a může trvat dlouho, nech telefon zapnutý. Když automatické stažení nevyjde, appka nabídne stažení přes prohlížeč a výběr souboru.
4. **CSM 25:** appka si z oficiálního webu sama stáhne instalačku CSM 25.2 (488 MB), ověří ji a rozbalí.

Hra **není** součástí APK. Appka stahuje pouze originální instalačku od autorů CSM.

Aktualizace: od verze 0.8 appka po otevření sama zjistí, jestli je venku novější verze, a nabídne tlačítko **AKTUALIZOVAT**. Napoprvé povol „Instalovat neznámé aplikace“ pro CSM 25. Hra i uložené pozice při aktualizaci zůstanou.

## Ovládání

| Gesto | Co udělá |
|---|---|
| Ťuknutí | levý klik |
| Dvě rychlá ťuknutí | dvojklik |
| Rychlé táhnutí jedním prstem | posouvání seznamů (kolečko myši) |
| Tlačítko 🔍 pod klávesnicí | zapne / vypne lupu: s ní se při podržení prstu ukáže nad prstem zvětšený výřez (Android 10+) |
| Podržet prst ~0,5 s (telefon cvakne), pak táhnout a pustit | přetažení – např. hráče v sestavě na místo jiného hráče |
| Ťuknutí dvěma prsty | pravý klik |
| Roztažení / stažení dvěma prsty | přiblížení / oddálení (až 4×), funguje i když první prst už táhne |
| Tažení dvěma prsty | posun přiblíženého obrazu |
| Stažení prstů až na doraz | obraz se sám vrátí na celé okno hry |
| Tlačítko ↺ vpravo nahoře (jen když je přiblíženo) | zpět na celé okno hry |
| Ťuknutí třemi prsty | zpět na celé okno hry |
| Ťuknutí do políčka ve hře | sama se otevře klávesnice s čísly; nahoře lišta **123 / ABC / ✕ Zavřít** přepne na písmena nebo klávesnici zavře; píše se rovnou do hry, Enter potvrdí |
| Tlačítko ⌨ vpravo nahoře | otevře/zavře numerickou klávesnici; **podržením** psaní textu (jména apod.) |
| Tlačítko ↩ vpravo dole | zpět na předchozí obrazovku (jako pravé tlačítko myši) |
| Tlačítko Zpět | menu (ukončení hry) |

Tip: tlačítkem pro celou obrazovku v horní liště CSM se hra roztáhne na celou výšku displeje.

## Záloha kariéry

Na úvodní obrazovce je **ZÁLOHOVAT KARIÉRU** – uloží do jednoho .zip (např. do Stažených) všechno, co hra po instalaci zapsala: uložené pozice, nastavení, složku `user`. **OBNOVIT ZÁLOHU** ji vrátí zpět (třeba po přeinstalaci appky nebo na jiném telefonu).

Přenos na PC: v zipu je složka `CSM27` (nebo `CSM25`) – její obsah zkopíruj do složky, kde máš hru nainstalovanou na PC. Z PC na mobil: zabal soubory z PC do zipu se stejnou strukturou (`CSM27/...`) a obnov ho v appce.

## Když něco nejde

Na úvodní obrazovce je přepínač **Rychlý režim** (výchozí zapnuto). Když by hra padala, vypni ho – bezpečný režim je pomalejší, ale nejstabilnější.


Když hra spadne, při dalším otevření appka ukáže tlačítko **ZKOPÍROVAT HLÁŠENÍ O CHYBĚ**. To pošli autorovi appky.
Pokud se hra nedostane do okna, zkus **ZKUSIT JINOU GRAFIKU**.

## Jak to funguje

- Základ je [Winlator](https://github.com/brunodev85/winlator-app) (LGPL-2.1, commit `f8a211ce`), upravený tak, aby po otevření rovnou připravil a spustil CSM.
- `winlator-csm.patch` obsahuje všechny úpravy (spouštěč CSM, dotykové ovládání, zoom, hlášení o pádech).
- APK se staví automaticky přes GitHub Actions (`.github/workflows/build.yml`): stáhne Winlator na daném commitu, aplikuje patch, přesune privátní cesty na `cz.csm.mobil` (`relocate_native.py`), zkompiluje Javu i nativní knihovny a APK podepíše.
- `tools/csm_helper.c` je malý pomocný program pro Windows, který ve Wine spustí hru a hlídá, jestli je textový kurzor v nějakém políčku (podle toho appka otevírá klávesnici). Překládá se při každém buildu.
- `map_csm.py` popisuje, jak se z oficiální instalačky vytahují soubory hry (rozložení bloků podle cicdec, BSD-3-Clause).

Czech Soccer Manager je hra týmu CSM ([csmweb.net](https://www.csmweb.net)). Tahle appka s nimi není oficiálně spojená.
