# RV There Yet? Collectibles

A collectibles tracker for *RV There Yet?* — every hat, pair of glasses and cassette tape, placed on a road-trip map at the checkpoint or stretch of road where you'll find it.

**Live:** https://danielriddell21.github.io/rv-there-yet-collectibles/

## Using it

Load your save to see which stops still have something for you: drop `PlayerProgression--1.sav` onto the page (or click to choose it). It lives at:

```
%LOCALAPPDATA%\Ride\Saved\SaveGames\<Steam ID>\
```

The save is read entirely in your browser and never uploaded.

## Checkpoint saves

Pick a stop on the map and use the download button in the bar below it. With "All checkpoints" selected, it downloads every save for that map. For all three maps at once: **[rv-checkpoint-saves.zip](https://github.com/danielriddell21/rv-there-yet-collectibles/releases/download/v1.1.0/rv-checkpoint-saves.zip)**. There are 56 run saves, one per checkpoint (CP00 is the start), each with the RV stocked with 49 kinds of item: tools, food and drink, supplies and roof gear. Nitroglycerin, treasure, crates, sunbeds, boats, tapes and golf gear aren't included.

| Map | Saves |
|---|---|
| Mabutts Valley | `MV-CP00` to `MV-CP17` |
| Mt. Yurbuttsk | `YB-CP00` to `YB-CP14` |
| St. Búttin Bay | `SB-CP00` to `SB-CP22` |

Golf Heaven isn't included, but the [golf helper mod](https://github.com/danielriddell21/rv-there-yet-golf-helper) can save and reload your scores there. To install, close the game, back up your save folder, and copy both files for each save you want (`MV-CP05.sav` and `MV-CP05.meta.sav`) into `%LOCALAPPDATA%\Ride\Saved\SaveGames\<Steam ID>\`. Full steps are in `INSTALL.txt` in the zip.

- Starting at a checkpoint may unlock its "reach checkpoint" achievement if you don't have it yet.
- The saves contain no player data and don't touch `PlayerProgression--1.sav`, which holds your unlocks.
- `tools/checkpoint-saves/generate.py` rebuilds `saves/` (the page downloads) and the full zip.
- Unofficial and fan-made. Use at your own risk.

## Development

It's a single static page (`index.html`) with no build step. Open it locally or serve the folder with any static server. GitHub Pages serves it from the `trunk` branch root.
