# Oasis Dance: sync your Oasis Ambient lamp to music

Oasis Dance syncs an Oasis Ambient lamp, the smart lamp from [heyoasis.com](https://heyoasis.com/), to the music playing in a Chrome tab. The light softens in quiet passages, changes color on the beat and flashes white on the drop. Chrome talks to the lamp **directly over Bluetooth Mesh**: no cloud, no Wi-Fi and no app while it runs.

> **Flashing lights.** Not recommended for people with photosensitive epilepsy. Avoid Music mode and its on-screen preview if you are sensitive to flashing lights.

**Try it without a lamp.** Open [Oasis Dance](https://shvilam.github.io/oasis-dance/oasis-music.html) in Chrome on a computer.
1. Press **Preview without a lamp**.
2. Switch to **Music** and press **Choose what's playing**.
3. Pick a tab that's playing music and turn on **Share tab audio**. The on-screen lamp shows what the light would do.

**Connect a real lamp.** Set it up in the official Oasis app first. You then export its Bluetooth keys once, which takes a few technical steps ([step 1](#1-export-your-lamp-keys-one-time)). Keep that file private.

**Just want a steady light?** Stay on **Color** to pick a color, set the brightness and start a turn-off timer.

Oasis Dance is an independent, unofficial project, not affiliated with [Oasis](https://heyoasis.com/) or Mixtiles. The lamp protocol was worked out from public sources and testing. The page only sends power, mode, color, brightness and blink commands. It never changes firmware or settings.

## What you need
- A Mac or PC with Bluetooth and **Chrome** or Edge. Safari and iPhone can't do Web Bluetooth.
- **Python 3** and **git**, for the key export. On a Mac, `xcode-select --install` adds both.
- An Oasis Ambient lamp set up in **your own** Oasis account.
- One-time: the lamp's mesh keys exported from your account (step 1).

## 1. Export your lamp keys (one time)
The keys live in your Oasis account. You sign in yourself, and only the mesh keys are saved to `~/oasis-credentials.json`.

1. Get this project and the exporter it builds on, LouisIV's open-source project (MIT):
   ```sh
   git clone https://github.com/shvilam/oasis-dance.git
   git clone https://github.com/LouisIV/oasis-ambient-custom-component.git
   ```
2. Copy the export helper into the exporter's `tools/` folder:
   ```sh
   cp oasis-dance/tools/manual_export.py oasis-ambient-custom-component/tools/
   ```
3. Run it:
   ```sh
   python3 oasis-ambient-custom-component/tools/manual_export.py
   ```
   It signs in with Google. Add `--apple` if you sign in with Apple.
4. Open the printed link in Chrome, with DevTools > Network open and "Preserve log" on. Sign in.
5. Find the last `applogin.heyoasis.com` request with status 302, and copy its `location` header (it starts with `rainmaker://`).
6. Paste it into the terminal within a few minutes.

Keep `~/oasis-credentials.json` private: anyone with it can control your lamps. If you ever **remove and re-add** the lamp in the Oasis app, it gets new keys, so export again. The helper never overwrites a file, so give the new one another name:
```sh
python3 oasis-ambient-custom-component/tools/manual_export.py ~/oasis-credentials-new.json
```
Then load it in the page: press **Lamp and saved keys** on the Connect step, or under **Advanced** > **1 · Mesh keys**, and choose **Choose another key file**.

## 2. Open the page
Use the [live page](https://shvilam.github.io/oasis-dance/oasis-music.html). There is nothing to install. Your keys stay in your browser, and the page sends no run logs.

When the music starts, the page downloads aubio, the library that finds the beats, from jsDelivr, or from unpkg if that fails. The browser checks the file against a fixed fingerprint before running it. Without internet, the page uses its simpler built-in beat detection.

Or run your own copy, which lets you edit `tuning.json` and saves run logs on your computer:
```sh
cd oasis-dance
python3 server.py
```
Your default browser opens **http://127.0.0.1:8765/oasis-music.html**. If that isn't Chrome or Edge, open the address there. Keep the terminal open while you use the page, and press Ctrl+C to stop.

Pick one of the two and stay with it. The browser keeps your key and settings separately for each address.

## 3. Use it
1. **Connect my lamp**, then **Choose key file**: pick the exported file. If it holds several homes or lamps, the page asks which one to use and saves only that home. Your choice is remembered in this browser. **Lamp and saved keys** changes the lamp, replaces the key file or removes the saved keys.
2. **Connect**, then pick your `OASIS_…` lamp in Chrome's popup. The lamp blinks green twice. The page remembers it, so next time Chrome shows only your lamp. That's handy where there are many Oasis lamps, like an office or a store. To start over, use **Show all lamps**, or Advanced > **Forget lamp**.
3. You land on the lamp screen. The switch at the top picks the mode: **Color** or **Music**. The page opens in the mode you used last.
4. For music, switch to **Music**, press **Choose what's playing**, pick the tab that's playing, and turn on **Share tab audio**. The lamp fills the screen, and the controls hide after a few seconds. Move the mouse to bring them back.

The bottom row is about the lamp, so it stays in both modes: the turn-off timer and **Back to Oasis app**. Phones can't share a tab's audio, so they show only Color.

Tips:
- Close the Oasis app on your phone. It can hold the lamp's Bluetooth connection.
- Don't refresh the page after you share the tab audio. Refreshing stops the share.
- It works best with songs between about 95 and 130 BPM that have a clear beat.

## Color mode and the turn-off timer
- **Color wheel:** the angle is the hue, and the distance from the center is how strong the color is. The center is white.
- **Brightness:** the slider, from 1% to 100%.
- **Turn off / Turn on:** switches the lamp. Choosing a color or brightness turns it back on.
- **Turn off in:** 5 minutes to 2 hours. When the time is up, the page fades the lamp out, puts it back in white mode so the Oasis app and its schedule work again, switches it off and disconnects. Press the active time again, or **Cancel**, to stop the timer. It keeps counting when you switch modes, and it stops the music show when it ends. **Turn off** cancels it.

The timer runs in the page, so keep the tab open and the computer awake until it ends. Without a connected lamp the screen works as a preview on the on-screen lamp.

## Light organ preview (Lamps · 3)
In Advanced, **Lamps · 1 / 3** switches the live music screen to a 3-lamp preview that works like a drum kit in light:

| Lamp | Role | What it shows |
|---|---|---|
| **Beat** (middle, big) | Your real lamp | The normal show, unchanged |
| **Mid** (virtual, left) | The backbeat, beats 2 and 4 | Contrasting color hits |
| **High** (virtual, right) | The off-beat | Short sparkles, only in loud parts |

How the virtual lamps behave in each part of the song:
- **Calm:** they glow softly behind your lamp.
- **Build:** they join one after the other and get brighter.
- **Drop:** everything goes white.

The virtual lamps run through the same lamp model as the real one: Bluetooth delay, mesh relay and the 200 ms fade. The small counter shows how many mesh messages per second three real lamps would need. Group messages count once, and about 15/s is comfortable.

## Advanced view
The **Advanced** link at the bottom right has the full controls: tests, modes, beat engine, tempo, logs, and the virtual-lamp delay model. Most people never need it.

## Tuning without code
`tuning.json` sets how each part of a song looks: calm / groove / peak / build, brightness, how dark it dims between beats, colors, and the white hit. When you run your own copy, the page reloads it every 3 seconds, so you can edit it while music plays.

## Files
| File | What it is |
|---|---|
| `index.html` | Forwards the short address, https://shvilam.github.io/oasis-dance/, to the app |
| `oasis-music.html` | The whole app in one file: UI, Bluetooth Mesh, beat engine, virtual lamp |
| `server.py` | Tiny local server (Python standard library only) that also saves run logs to `logs/` |
| `tuning.json` | Look and feel per song section |
| `lib/rtbpm.min.js` | realtime-bpm-analyzer (Apache-2.0), used for tempo |
| `tools/manual_export.py` | Key export helper (runs inside LouisIV's repo) |
| `LICENSE`, `THIRD-PARTY-NOTICES.md` | The license, and the licenses of the bundled parts |
| `LAMP-TECH-NOTES.md` | What we know about the lamp, and how sure we are |

## Troubleshooting
| Symptom | Fix |
|---|---|
| "That lamp doesn't match your keys" | You picked someone else's lamp, or yours was re-added in the Oasis app and has new keys. Pick another lamp, or export the keys again under a new file name and load that file (step 1). |
| "already exists; pass another path" when exporting | An earlier key file is still there. Add a new file name to the command (step 1). |
| "Not found. Keep the lamp close and the Oasis app closed." | Close the Oasis app on your phone, bring the computer closer, and click Connect again. |
| Chrome shows a long list of `OASIS_…` lamps | Pick yours. Its name is in Advanced after the first connect. |
| Oasis app can turn the lamp on/off and dim it, but not change its white tone, and the schedule stops | The page left the lamp in color mode. Press **Back to Oasis app** on the lamp screen, or Advanced > **Disconnect**. That sets white mode, 3000 K and 60%, and frees the Bluetooth link. |
| "Port 8765 is busy" | The server is already running. Just open the URL. |
| Light is late or misses beats | Advanced > Lead ms "auto" should be ticked. Also keep the target set to the single lamp, not a room. |
| Page looks old | Refresh with Cmd+Shift+R. |

## Common questions
**Can Oasis lights sync to music?** An Oasis Ambient lamp can, with this page. It plays the light show from a Chrome tab on a computer. The Oasis bulbs haven't been tested.

**Can I change the color of an Oasis Ambient lamp?** Yes. Choose **Color**, then pick from the wheel. When you're done, press **Back to Oasis app** to put the lamp back in white mode.

**Does it work on an iPhone?** Only as an on-screen preview, and without music. Safari and Chrome on iPhone can't reach the lamp over Bluetooth.

**Do I still need the Oasis app?** Yes, to set the lamp up. You also need a one-time key export ([step 1](#1-export-your-lamp-keys-one-time)).

**Is this made by Oasis?** No. It's independent, and it has nothing to do with the band either.

## Visitor counts
The public page counts visits and steps such as "lamp connected" with [GoatCounter](https://www.goatcounter.com/help/privacy). It sets no cookies and never sends your keys, lamp or music. To opt out in your browser, open the page once with `#dont-count-me` at the end of the address. Local copies and forks count nothing.

## More ways to use Oasis lights
For the lamps and their companion app, start with [Oasis](https://heyoasis.com/). These independent projects offer other ways to use them. Checked in December 2026.

| Project | What you can do | Where it runs | How it reaches the lights |
|---|---|---|---|
| **Oasis Dance** | Sync a lamp to a song, preview it on screen or pick a steady color | Chrome or Edge on a computer | Bluetooth Mesh |
| [Oasis Lights by msafar024](https://github.com/msafar024/oasis-lights) | Follow music through the phone's microphone, run color effects and control several rooms | A web page: Chrome on Android, or the Bluefy app on iPhone. Set up for the author's own lamps, so expect to edit it for yours | Bluetooth Mesh |
| [Afterglow](https://github.com/ljohn2/RGB-for-oasis) | Save RGB colors, schedule a room and use a home-screen widget | Android, or a web app with a local Python service | Oasis cloud |
| [Oasis Lights for Mac](https://github.com/malpern/oasis-lights-mac) | Choose custom colors and white presets from a Mac | macOS with a local bridge, optional Home Assistant | Bluetooth Mesh |
| [Oasis Ambient Local BLE](https://github.com/LouisIV/oasis-ambient-custom-component) | Experiment with RGB and white temperature | Home Assistant. Experimental: its README says lamp control from there isn't confirmed yet | Bluetooth Mesh |
| [Oasis for Home Assistant](https://github.com/sciyoshi/oasis-mesh) | Automate power, brightness and white temperature, with an offline option | Home Assistant | Bluetooth Mesh first, Oasis cloud as a fallback you can turn off |
| [Oasis Lights](https://github.com/longweekendprojects/oasis-lights) | Control power, brightness and warmth from anywhere | Home Assistant | Oasis cloud |
| [Oasis lights for Home Assistant](https://github.com/jameswestover/oasis_ha) | Control each room as a single light and select white presets | Home Assistant | Oasis cloud |

Setup can still need an Oasis account and internet access, even where control is local. Supported models and testing on real lamps vary, so check each project's notes before installing.

**Explore further.** Try [Afterglow's color preview](https://ljohn2.github.io/RGB-for-oasis/#preview), read the [Oasis Lights technical field guide](https://malpern.github.io/oasis-lights-mac/), or see [what oasis-mesh has and hasn't tested on real lamps](https://github.com/sciyoshi/oasis-mesh/blob/main/docs/research.md).

## License
Oasis Dance is under the [MIT license](LICENSE). It uses aubio to find the beats. aubio is GPL-3.0 and isn't in this repository: the page downloads it from a public server when the music starts. If you ship a version that includes aubio, follow the GPL. Details are in [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).

## Credits
- [LouisIV/oasis-ambient-custom-component](https://github.com/LouisIV/oasis-ambient-custom-component) (MIT): the Bluetooth Mesh encoder was ported from it, and the key export helper runs on its exporter.
- [malpern/oasis-lights-mac](https://github.com/malpern/oasis-lights-mac), [msafar024/oasis-lights](https://github.com/msafar024/oasis-lights) and [longweekendprojects/oasis-lights](https://github.com/longweekendprojects/oasis-lights): lamp protocol research. See `LAMP-TECH-NOTES.md`.
- aubio through aubiojs, and realtime-bpm-analyzer: beat and tempo detection.
