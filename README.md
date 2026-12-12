<div align="center">

# Link's Dungeon

A side-scrolling dungeon crawler game I made in Grade 10, rebuilt so it runs at the right speed on any computer.

[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.8--3.13-3776ab)](pyproject.toml)
[![pygame](https://img.shields.io/badge/pygame-2.6.1-green)](pyproject.toml)
[![Platform](https://img.shields.io/badge/download-Windows-lightgrey)](https://github.com/ramos-ahron/Links-Dungeon/releases/latest)

[Download](#download-and-play-windows) · [Controls](#controls) · [How it plays](#how-it-plays) · [Timing fix](#how-the-timing-fix-works) · [Run from source](#reproduce-it)

<img src="docs/screenshots/parkour.png" width="640" alt="The start of the parkour level: Link jumps between stone blocks below a vine wall">

</div>

## Highlights

- Two levels: a parkour course with eight enemies, then a boss room with a mace knight.
- Every enemy and the boss pick an attack from how far away you are.
- Three kinds of block (normal wall, vine wall, spikes) and three bars (health, shield, stamina).
- The Windows build is one 15 MB file with every image inside it, so nothing needs installing.
- The game runs at the same speed on a 30 FPS machine and a 240 FPS machine, and two automated tests check it.
- The code is built on pygame [[1]](#references), and the player and boss sprites come from _A Link to the Past_ [[2]](#references)[[3]](#references).

## Contents

- [Why this exists](#why-this-exists)
- [Download and play (Windows)](#download-and-play-windows)
- [How it plays](#how-it-plays)
- [Controls](#controls)
- [How the timing fix works](#how-the-timing-fix-works)
- [Reproduce it](#reproduce-it)
- [Repository layout](#repository-layout)
- [Limitations](#limitations)
- [Authors](#authors)
- [References](#references)
- [License](#license)

## Why this exists

Ahron Ramos and Marcus Reid made the game in Grade 10 as one long script, between 2,924 and 3,034 lines depending on the version in [`legacy/`](legacy/).
Every speed in it was tuned by feel on a slow school computer.
Modern computers run the game much faster than that, so the original feels wrong today.
This repository splits the script into modules and fixes the speed, without changing the game logic.

```mermaid
flowchart LR
    A["Tuned on a slow school PC<br/>(speeds counted per frame)"] --> B["Code asked for 70 FPS<br/>clock.tick(70)"]
    B --> C["Modern PC reaches 70 FPS<br/>game runs too fast"]
    C --> D["Cap at 40 FPS and catch up<br/>when a PC is slower"]
```

The diagram shows why the speed was wrong and what changed.
It does not show where 40 comes from: it is an estimate of how fast the old computer ran, and nothing in the code records it.

## Download and play (Windows)

Go to the [latest release](https://github.com/ramos-ahron/Links-Dungeon/releases/latest), download `LinksDungeon.exe`, and double-click it.
You don't need to install Python or anything else: the game and all its images are inside that one file.

Windows may show "Windows protected your PC" the first time, because the file isn't signed.
Click **More info**, then **Run anyway**.
A console window opens next to the game and lists the rules and controls.

## How it plays

```mermaid
flowchart LR
    P["Parkour level<br/>climb, dodge spikes"] --> E["Kill all 8 enemies"]
    E --> D["A door appears<br/>press O"]
    D --> B["Boss room<br/>mace knight"]
    B --> T["Boss dies<br/>press T for the trophy"]
```

The first level is a parkour course: climb walls covered in vines, avoid spikes, and fight eight enemies.
When every enemy is dead, a door appears and leads to the boss room.
Beat the boss and pick up the trophy to win.

### Enemies and the boss

<p align="center">
  <img src="docs/diagrams/enemy-ai.svg" width="820" alt="Enemy and boss behaviour by distance. The enemy shoots arrows when far, runs at you when near and swings a sword when adjacent. The boss throws a mace when far, grabs with a chain at middle range, walks toward you when near and hits when adjacent.">
</p>

Each enemy turns to face you, shoots arrows when you are far away, runs at you when you get close, and swings a sword when you are right next to it.
The boss throws his mace when you are far away, grabs you with a chain at middle range, walks toward you, and hits you when you are close.
The diagram gives the order of the attacks, not the distances.

### Blocks

<p align="center">
  <img src="docs/diagrams/blocks.svg" width="820" alt="The three block types. Normal walls can be walked on but not climbed or passed. Vine walls can be climbed up, down and sideways. Spikes hurt on touch; there is no other fall damage.">
</p>

Each kind of block works the same way on all four sides.

### Bars

The panel in the top-left shows three bars:

- Red: health. It does not come back.
- White: shield. It takes hits before your health does and slowly refills. It was added after both playtesters said arrows were too hard to block.
- Blue: stamina. Each bow shot uses some, and it refills over time.

<details>
<summary><b>More screenshots</b></summary>
<br>

| | |
| --- | --- |
| ![Link swings his sword at an enemy, with a second enemy and spikes nearby](docs/screenshots/enemies.png) | ![The boss room: Link attacks the mace knight, whose health bar runs across the top](docs/screenshots/boss.png) |
| ![Later in the boss fight: Link's shield is down to 4 of 10 and the boss has lost health](docs/screenshots/boss-fight.png) | |

</details>

<details>
<summary><b>Art credits</b></summary>
<br>

The enemy sprites [[4]](#references), health bar [[5]](#references), walls [[6]](#references), spikes [[7]](#references), parkour background [[8]](#references) and boss room [[9]](#references) come from the sources listed in the references.

</details>

## Controls

| Key         | Action                                           |
| ----------- | ------------------------------------------------ |
| A / D       | Move left / right                                |
| Space       | Jump                                             |
| W / S       | Climb up / down a vine wall                      |
| Mouse click | Attack with the current weapon                   |
| 1 / 2       | Switch to sword / bow and arrow                  |
| O           | Open the door to the boss room (once it appears) |
| T           | Pick up the trophy after the boss dies           |

## How the timing fix works

<p align="center">
  <img src="docs/diagrams/game-loop.svg" width="820" alt="Game loop: wait for the next 1/40 s slot, run game logic, draw and read input, then run logic-only catch-up frames while a slow machine is behind.">
</p>

Every speed in the game is counted in frames, not seconds.
Walking moves the world 4 pixels per frame, gravity adds 0.12 per frame, a sword swing hits on frame 40, and the shield refills after a set number of frames.

`loop.run()` makes two changes to the original loop:

1. It caps the game at `TUNED_FPS = 40` frames per second instead of 70. On a fast machine, this is the only change.
2. On a machine too slow for 40, it keeps track of how far behind it is. When it falls half a frame or more behind, it runs extra frames with drawing turned off (`frame(render=False)`) until it has caught up. Game logic is the same in every frame; only the drawing is skipped.

The per-frame game code is unchanged.
Moving everything to time-based movement would have meant rewriting it, because much of the code checks for exact frame numbers (`if count == 15`) and the collision checks expect small, fixed steps.
To change the speed of the whole game, edit `TUNED_FPS` in [`game/loop.py`](game/loop.py).

The diagram shows each frame as update, then draw, then input.
In the code, `frame()` runs a few updates, draws, runs the rest of the updates, flips the screen, and reads input last, the same order as the original.

### Tests

| Test | What it does |
| --- | --- |
| [`tests/test_smoke.py`](tests/test_smoke.py) | Starts the real game with no window, holds D for about 300 frames, closes it, and checks that it reached the normal ending. |
| [`tests/test_timing.py`](tests/test_timing.py) | Fakes a 30 FPS machine and a 240 FPS machine, holds D for one second on each, and checks that the world scrolled the same distance (within 5%). |

Both use only Python's built-in `unittest`.

## Reproduce it

> [!IMPORTANT]
> The repository holds the source, all 172 images, the tests and the build script. The Windows executable is not in the repository: it is attached to the [latest release](https://github.com/ramos-ahron/Links-Dungeon/releases/latest).

```mermaid
flowchart LR
    S["uv run main.py<br/>creates .venv, runs the game"] --> T["uv run python -m unittest ...<br/>smoke and timing tests"]
    T --> B["uv run --group build build.py<br/>dist/LinksDungeon.exe"]
```

Each step is independent: you can run the game without running the tests or building.

### Run from source

You need [uv](https://docs.astral.sh/uv/getting-started/installation/) [[10]](#references).
From the project folder, on any OS:

```bash
uv run main.py
```

The first run creates `.venv` with Python 3.12 (from `.python-version`) and the pygame version locked in `uv.lock`.
uv downloads Python 3.12 if you don't have it.
The game needs Python 3.8 to 3.13, because pygame 2.6.1 has no packages for 3.14 yet.
It finds its images relative to its own files, so `uv run --project <path> <path>/main.py` works from another folder too.

### Run the tests

```bash
uv run python -m unittest discover -s tests -v
```

### Build an executable

```bash
uv run --group build build.py
```

This adds PyInstaller [[11]](#references) (the `build` group in `pyproject.toml`) to `.venv` and packs the game and all of `assets/` into one file: `dist\LinksDungeon.exe` on Windows, `dist/LinksDungeon` on macOS and Linux.
The build keeps the console window, because the game prints its rules and controls there.

PyInstaller can only build for the system it runs on, so run `build.py` on each OS you need.
The Windows build has been tested; the macOS and Linux builds have not.
On macOS the file is unsigned, so the first time you may have to right-click it and choose Open.

## Repository layout

<p align="center">
  <img src="docs/diagrams/module-map.svg" width="760" alt="Module map: main.py starts both levels, which run through loop.py and share the gameplay, sprite and state modules; sprites load images from assets.">
</p>

```text
main.py                 entry point
game/
  loop.py               window setup, text drawing, the core loop and the timing fix
  state.py              one shared object that holds every game variable
  player.py             player animations, stats, damage and death, collisions, attacks
  physics.py            gravity, world scrolling, the looping background
  enemies.py            the eight enemies: animations, AI, arrows
  sprite.py             the Sprite class every object uses
  assets.py             finds image files next to the program (or inside the .exe)
  colors.py             colour constants
  levels/parkour.py     the normal level
  levels/boss.py        the boss room
assets/                 all 172 images
tests/                  smoke test and timing test
docs/                   the original planning document, diagrams (with their build script) and screenshots
legacy/                 three earlier versions of the game, kept unchanged
build.py                one-command build
pyproject.toml          dependencies (pygame; PyInstaller in the "build" group)
uv.lock                 exact versions uv installs
.python-version         the Python version uv uses (3.12)
```

The cleanup kept the game logic as it was: each global variable became a field on the `state` object (`health` became `state.health`), and each level's `frame()` calls the pieces in the same order as the original loop.
A frame-by-frame replay of the old and new code gave identical screens and variables.

The `legacy/` versions are the earlier files from the same folder: `Final Project.py`, `Final Project (Clean).py`, and an easier tuning in `Final Project (Easy).py`.
All three start straight in the boss room.
They still expect the old flat folder, so they won't run from `legacy/` as they are.

The two diagrams `enemy-ai.svg` and `blocks.svg` are built by [`docs/diagrams/build_diagrams.py`](docs/diagrams/build_diagrams.py).
`game-loop.svg` and `module-map.svg` are written by hand.

## Limitations

These bugs come from the original game.
The cleanup kept the game logic as it was, so they are all still there.

- [ ] You can go through walls at their edges.
- [ ] Hitting the left side of the spikes can do a lot of damage.
- [ ] The player gets stuck if you fire the bow with no stamina.
- [ ] Enemies can walk into each other.
- [ ] Some animations lag or glitch, especially in the boss room, including the chain and the death animations.
- [ ] The red part of the health bar for enemies 2 to 8 is drawn at enemy 1's height.
- [ ] Pressing T after the boss dies but before its death animation ends crashes the game (`trophy` doesn't exist yet).

## Authors

| Name | Contribution |
| --- | --- |
| Ahron Ramos | Enemy and boss AI, how each type of block behaves, player movement and attacks, damage, textures and animations. |
| Marcus Reid | Parkour course design and tuning, sprite animations, planning. |

## References

1. pygame 2.6.1, the game library. https://www.pygame.org
2. Player sprite sheet, from _The Legend of Zelda: A Link to the Past_ (Nintendo). http://www.zeldagalaxy.com/wp-content/img/sprites/snes/lttp/link-2.gif
3. Boss sprite sheet (mace knight), from the same game. http://www.zeldagalaxy.com/wp-content/img/sprites/snes/lttp/mace-knight.gif
4. Enemy sprite sheet. https://opengameart.org/forumtopic/wip-simple-roguelike-spritesheet-and-tileset
5. Health bar. https://soul-knight.fandom.com/wiki/HUD
6. Walls. http://pixelartmaker.com/art/6b5b87ade3ed58e
7. Spikes. https://www.pixilart.com/art/spike-trap-2daea9f37ca2c48
8. Parkour background. https://steamcommunity.com/sharedfiles/filedetails/?id=1434609021
9. Boss room. https://www.nexusmods.com/darkestdungeon/mods/686
10. uv, the Python project manager used to run the game. https://docs.astral.sh/uv/
11. PyInstaller, used to build the executable. https://pyinstaller.org

Sources 2 to 9 are listed in the project's planning document.

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.
