# Oasis Dance

Makes a Mixtiles **Oasis Ambient** lamp react to the music playing in a Chrome tab: colour hits on the beat, calm in quiet parts, ramps up on builds, and a white hit on the drop. It talks to the lamp **locally over Bluetooth Mesh**, straight from Chrome. No cloud, no Wi-Fi, no app needed while it runs.

> Unofficial hobby project. The lamp protocol was worked out from public sources and testing, not from Mixtiles. It only sends power, mode, colour, brightness and blink commands. It never changes firmware or settings.
>
> Flashing light: not recommended for people with photosensitive epilepsy.

## What you need
- A Mac (or PC) with **Chrome** and Bluetooth. Safari and iPhone can't do Web Bluetooth.
- **Python 3** (already on macOS).
- An Oasis Ambient lamp set up in **your own** Oasis account.
- One-time: the lamp's mesh keys exported from your account (step 1).

## 1. Export your lamp keys (one time)
The keys live in your Oasis account. You sign in yourself, and only the mesh keys are saved to `~/oasis-credentials.json`.

1. Get the exporter. It's LouisIV's open-source project (MIT):
   ```sh
   git clone https://github.com/LouisIV/oasis-ambient-custom-component.git
   ```
2. Copy `tools/manual_export.py` from this folder into that repo's `tools/` folder.
3. Run it:
   ```sh
   python3 tools/manual_export.py
   ```
   Add `--apple` if you sign in with Apple.
4. Open the printed link in Chrome, with DevTools > Network open and "Preserve log" on. Sign in.
5. Find the last `applogin.heyoasis.com` request with status 302, and copy its `location` header (it starts with `rainmaker://`).
6. Paste it into the terminal.

Keep `~/oasis-credentials.json` private: anyone with it can control your lamps. If you ever **remove and re-add** the lamp in the Oasis app, it gets new keys, so export again.

## 2. Run it
```sh
cd music-sync
python3 server.py
```
Chrome opens at **http://127.0.0.1:8765/oasis-music.html**. Keep the terminal open while you use the page, and press Ctrl+C to stop.

## 3. Use it (Simple view)
1. **Get started**, then **Choose key file**: pick `~/oasis-credentials.json`. It's remembered on this computer after the first time.
2. **Connect**, then pick your `OASIS_…` lamp in Chrome's popup. The lamp blinks green twice. The page remembers it, so next time Chrome shows only your lamp. That's handy where there are many Oasis lamps, like an office or a store. To start over, use **Show all lamps**, or Advanced > **Forget lamp**.
3. You land on the lamp screen. The switch at the top picks the mode: **Colour** or **Music**. The page opens in the mode you used last.
4. For music, switch to **Music**, press **Choose what's playing**, pick the tab that's playing, and tick **Share tab audio**. The lamp fills the screen, and the controls hide after a few seconds. Move the mouse to bring them back.

The bottom row is about the lamp, so it stays in both modes: the turn-off timer and **Back to Oasis app**. Phones can't share a tab's audio, so they show only Colour.

Tips:
- Close the Oasis app on your phone. It can hold the lamp's Bluetooth connection.
- Don't refresh the page after you share the tab audio. Refreshing stops the share.
- It works best with songs between about 95 and 130 BPM that have a clear beat.

## Colour mode and the turn-off timer
- **Colour wheel:** the angle is the hue, and the distance from the centre is how strong the colour is. The centre is white.
- **Brightness:** the slider, from 1% to 100%.
- **Turn off / Turn on:** switches the lamp. Choosing a colour or brightness turns it back on.
- **Turn off in:** 5 minutes to 2 hours. When the time is up, the page fades the lamp out, puts it back in white mode so the Oasis app and its schedule work again, switches it off and disconnects. Press the active time again, or **Cancel**, to stop the timer. It keeps counting when you switch modes, and it stops the music show when it ends. **Turn off** cancels it.

The timer runs in the page, so keep the tab open and the computer awake until it ends. Without a connected lamp the screen works as a preview on the on-screen lamp.

## Light organ preview (Lamps · 3)
In Advanced, **Lamps · 1 / 3** switches the live music screen to a 3-lamp preview that works like a drum kit in light:

| Lamp | Role | What it shows |
|---|---|---|
| **Beat** (middle, big) | Your real lamp | The normal show, unchanged |
| **Mid** (virtual, left) | The backbeat, beats 2 and 4 | Contrasting colour hits |
| **High** (virtual, right) | The off-beat | Short sparkles, only in loud parts |

How the virtual lamps behave in each part of the song:
- **Calm:** they glow softly behind your lamp.
- **Build:** they join one after the other and get brighter.
- **Drop:** everything goes white.

The virtual lamps run through the same lamp model as the real one: Bluetooth delay, mesh relay and the 200 ms fade. The small counter shows how many mesh messages per second three real lamps would need. Group messages count once, and about 15/s is comfortable.

## Advanced view
The **Advanced** link at the bottom right has the full controls: tests, modes, beat engine, tempo, logs, and the virtual-lamp delay model. Most people never need it.

## Tuning without code
`tuning.json` sets how each part of a song looks: calm / groove / peak / build, brightness, how dark it dims between beats, colours, and the white hit. The page reloads it every 3 seconds, so you can edit it while music plays.

## Files
| File | What it is |
|---|---|
| `oasis-music.html` | The whole app in one file: UI, Bluetooth Mesh, beat engine, virtual lamp |
| `server.py` | Tiny local server (Python standard library only) that also saves run logs to `logs/` |
| `tuning.json` | Look and feel per song section |
| `lib/aubio.js` | aubio beat tracker (aubiojs, MIT wrapper; aubio itself is GPL-3) |
| `lib/rtbpm.min.js` | realtime-bpm-analyzer (Apache-2.0), used for tempo |
| `tools/manual_export.py` | Key export helper (runs inside LouisIV's repo) |
| `LAMP-TECH-NOTES.md` | What we know about the lamp, and how sure we are |

## Troubleshooting
| Symptom | Fix |
|---|---|
| "Your lamp has new keys" / "Beacon from a different network" | The lamp was re-added in the app. Export the keys again (step 1). |
| "no network beacon within 15 s" | Close the Oasis app on your phone, bring the computer closer, and click Connect again. |
| Chrome shows a long list of `OASIS_…` lamps | Pick yours (the name is in Advanced after the first connect). Picking someone else's lamp gives "That lamp doesn't match your keys". |
| Oasis app can turn the lamp on/off and dim it, but not change its white tone, and the schedule stops | The page left the lamp in colour mode. Press **Back to Oasis app** on the lamp screen, or Advanced > **Disconnect**. That sets white mode, 3000 K and 60%, and frees the Bluetooth link. |
| "Port 8765 is busy" | The server is already running. Just open the URL. |
| Light is late or misses beats | Advanced > Lead ms "auto" should be ticked. Also keep the target set to the single lamp, not a room. |
| Page looks old | Refresh with Cmd+Shift+R. |

## Credits
The Bluetooth Mesh encoder was ported from LouisIV/oasis-ambient-custom-component (MIT). The lamp protocol knowledge builds on several community projects; see `LAMP-TECH-NOTES.md`.
