# Crazy Shot

<img src="design/previews/Crazy-Shot-Start-Screen.png" alt="Crazy Shot title screen with a golf ball on the green and the Press Start prompt" width="480">

A trick bank-shot mini-golf game for ModRetro Chromatic and Game Boy Color. Each hole fits on one screen. The short aim guide ends at the rail, so you have to read the bounce yourself. Miss by a few pixels? Play the next shot from where the ball stops.

[![A putt banks off two timber rails beside the aqueduct and drops into the cup on Hole 02](design/previews/Crazy-Shot-Bank.gif)](design/previews/Crazy-Shot-Gameplay.webm)

**[Watch the original two-hole round with sound · 24 seconds](design/previews/Crazy-Shot-Gameplay.webm)**

## Play in your browser

1. [Download CrazyShot.gbc](https://github.com/garethjw/crazy-shot/releases/latest/download/CrazyShot.gbc).
2. Open [binjgb](https://binji.github.io/binjgb/), choose **Upload**, and select the downloaded file. Select **CrazyShot.gbc** in the file list and click **Play**.
3. Press **Enter** to start. Aim with **← / →**. Tap **X** for a short putt or hold and release **X** for a full one. **Z** returns you to the tee.

## The course

The source build has nine playable holes (par 22) of a planned 18. Each hole has a landmark to help you read the shot.

| Hole | Par | What to look for |
| --- | --- | --- |
| 01 | 2 | Look for the timber rail beside the millpond. A single bank can take the ball around the bend to the cup. |
| 02 | 3 | Two angled rails beside the stone aqueduct set up a double bank. Short putts give you another way through. |
| 03 | 2 | An apple tree splits the green. Its octagonal timber planter can take a bank from any side. |
| 04 | 2 | A train stands across the green. Line up both open carriage doors to reach the pin. |
| 05 | 3 | Follow the three bends past the bandstand. Short putts can set up the corners. |
| 06 | 2 | At the boathouse, play left of the dock or bank off the opposite timber. |
| 07 | 3 | Cross the diagonal bridge between the waterfalls. Both sides can turn a shot. |
| 08 | 2 | Read the upper-left corner above the sundial’s diamond rim. |
| 09 | 3 | The locked keep divides the castle gates. Both passages reach the courtyard. |

<img src="design/previews/Hole-01-playable.png" alt="Hole 01 beside the windmill and pond" width="240"> <img src="design/previews/Hole-02-playable.png" alt="Hole 02 below the aqueduct with two angled timber rails" width="240">

![Holes 03, 04 and 05 on the Game Boy Color screen](design/previews/Holes-03-05-playable.png)

<img src="design/previews/Hole-06-playable.png" alt="Hole 06 at the boathouse, with the dock and opposite timber bank rail" width="240"> <img src="design/previews/Hole-07-playable.png" alt="Hole 07's diagonal bridge crossing between two waterfalls" width="240">

<img src="design/previews/Hole-08-playable.png" alt="Hole 08's diamond-rimmed sundial on the green" width="240"> <img src="design/previews/Hole-09-playable.png" alt="Hole 09's locked keep between two castle gates" width="240">

Every putt counts as one stroke. Par gives you a target for each hole. **Park Records ranks the five lowest round totals** and saves them on the cartridge. A qualifying round earns three initials. Earlier rounds keep their place on a tie. Your last initials carry over to the next entry. The nine-hole course has its own leaderboard. It inherits initials from the five-hole board, or the two-hole board if there is no five-hole entry. Both earlier boards stay intact on the cartridge.

## Controls

| Action | Chromatic | GB Studio web preview |
| --- | --- | --- |
| Start a round | Start | Enter |
| Aim in two-degree steps, or hold to sweep | Left / Right | ← / → |
| Short putt | Tap A | Tap Z |
| Full putt | Hold A until “Release for full”, then release | Hold Z, then release |
| Return to the tee, keeping the strokes already taken | B | X |
| Advance after a hole, continue from the scorecard, or play again | A | Z |
| Change a letter when entering initials | Up / Down | ↑ / ↓ |
| Confirm a letter / go back one letter | A / B | Z / X |

## Play or build

With a copy of `CrazyShot.gbc`, open the file in a Game Boy Color emulator. On a Chromatic with a writable Codex demo cartridge, connect the handheld over USB in developer mode and choose **Homebrew** in MRUpdater to flash the ROM.

To build from source, open [project.gbsproj](project.gbsproj) in **GB Studio 4.3.2**. Choose **Play** to run it, or **Export → Export ROM** to create a cartridge image in the local `build/` folder. The putting physics, sound effects and score handling live in the [putting engine](plugins/putting/engine). The [course design guide](design/course-design.md) explains how the landmarks, artwork and collision rails fit together.

## Automated playtests

Place the exported ROM at `build/CrazyShot.gbc`. From the repository root, run these with the Python environment that has the Chromatic plugin’s PyBoy emulator installed.

```sh
python tests/playtest_title.py
python tests/playtest.py
python tests/playtest_audio.py
```

The tests play the ROM. They start rounds at different points in the title music, play all nine holes, bank off the tree planter, shoot through the carriage, finish the zigzag in one or three putts, play the par and ace routes on 06–09, check nine-hole scores after a power cycle and preserve earlier saves, and listen for the cup jingle and Park Records theme.

## Licence

Crazy Shot is released under the [MIT licence](LICENSE). The [third-party notices](licenses) cover the starter assets and runtime components.
