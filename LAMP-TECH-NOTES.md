# Oasis Ambient: technical notes for driving it hard over Bluetooth

Written 2026-11-17. Each line is marked with how sure we are:
**[K]** known from public evidence (boot log, decoded app, FCC photos, other people's live tests).
**[D]** an ESP-IDF / ESP-BLE-MESH default. Oasis may have changed it.
**[G]** my inference.

## 1. The lamp

| Part | Detail | |
|---|---|---|
| SoC | ESP32-C6: one 160 MHz RISC-V core, ~512 KB SRAM, Wi-Fi 6 + BLE 5 + 802.15.4 on **one shared 2.4 GHz radio** | K |
| Firmware | ESP-IDF 5.4.3, project `ambient_2_0`. Installed lamps report fw 2.22.26. Secure Boot v2 (signed images only) | K |
| Flash | 8 MB: two OTA slots, NVS, LittleFS, core-dump partition | K |
| LED engine | SM5235E driver, **5 channels** (R, G, B, warm white, cool white), 9 LEDs, **200 ms built-in fade** | K (boot log) |
| White | Calibrated warm/cool mix, 2000–4000 K (2000 K = 100% warm … 4000 K = 100% cool) | K |
| Local radio | Bluetooth Mesh node + GATT **Proxy** (service 0x1828). Vendor model 0x02E5C00A | K |
| Cloud | Keeps a Wi-Fi/MQTT link to ESP RainMaker on AWS at the same time | K |

## 2. The path of one command

```
Chrome (Mac) ─BLE GATT write, 20-byte chunks─► gateway lamp (proxy)
   gateway: reassemble → check NetMIC → replay check → AppKey decrypt → vendor model → LED driver
   if dst is a group/all: gateway re-advertises it on the mesh (TTL-1) ─► other lamps do the same
```

Sizes per message (from our encoder):

- Colour/brightness/power: 1 network PDU of 20–26 bytes, which is **1–2 GATT writes**.
- Light Blink: 14-byte access message, **segmented** into 2 network PDUs, which is **4 GATT writes**.

## 3. Where the limits are

**a) BLE link Mac → gateway.**
- Write-without-response, 20 bytes per write.
- macOS connection interval is typically 15–30 ms, with several packets per interval. **[G]**
- That gives tens of messages per second. **This is not the bottleneck.**
- The risk is the Mac's send queue filling up and dropping writes silently. The page waits for each write and adds `Write gap ms`.

**b) Shared radio on the lamp (coexistence).**
- The C6 time-shares one radio between Wi-Fi (its cloud link) and BLE. **[K]** for the chip.
- Expect **jitter**: some commands land 20–100 ms late, and occasional packets get retried. **[G]**
- Very high BLE rates can also delay the lamp's own Wi-Fi traffic. **[G]**

**c) Mesh relaying (only when Target is a room or All).**
- Each node re-broadcasts a group message. ESP-BLE-MESH defaults: network transmit 3× at about 20 ms, and relay retransmit about 3×. **[D]**
- Advertising buffers are limited (`BLE_MESH_ADV_BUF_COUNT` 60). **[D]**
- So the realistic flooding budget is **about 8–15 group messages per second** before queues back up and lamps start dropping. **[G]**
- Unicast to the gateway lamp itself is delivered locally, with no flooding. **[G]**
- **TTL:** use 2–3 in a single home. msafar and LouisIV use 5, which is more re-broadcasting than a few lamps need. The page now defaults to 3.

**d) Segmented messages (Light Blink).**
- ESP-BLE-MESH reassembles **one incoming segmented message at a time** (`RX_SEG_MSG_COUNT` 1). **[D]**
- A new segmented message from the same sender while one is still incomplete gets dropped or cancels the first.
- For group destinations there are no segment acknowledgements, so a lost segment means a lost flash.
- **Keep blinks at least 250 ms apart.**

**e) Replay protection list (RPL). This one bites.**
- Each lamp remembers the last sequence number per *sender address*. The list is small: `BLE_MESH_CRPL` defaults to **10 senders**. **[D]**
- If you keep inventing new sender addresses (new browser, cleared storage, Reset), the list fills and **the lamp starts rejecting newcomers**. That can include the official app.
- That's the "lockout" msafar hit.
- The page keeps **one fixed sender address and a counter that only goes up**, both stored in the browser. **Don't clear site data for 127.0.0.1.** Use the same browser each time.

**f) Sequence numbers.**
- 24-bit, so about 16.7 M messages per sender per IV index.
- At 10 messages/s that's about 19 days of nonstop music. Not a concern.
- Never reuse a number. The page reserves blocks of 256 ahead in storage, so a crash can't step back.

**g) The 200 ms fade (the visual limit).**
- The firmware fades every change over about 200 ms. **[K]**
- Changes faster than about 5 per second blur into each other. **That's why music looked "dissolved".**
- For punch, send **fewer, bigger** changes: a jump to a new colour at 100%, then a deep dim before the next beat. That's what Beat steps and SHOW do.
- Light Blink with 0 ms transition is the only command that carries its own transition time.

**h) Flash wear.**
- **[G]** If the firmware saves colour/brightness to NVS on every command (common, so state survives a power cut), sustained high rates mean many flash writes.
- NVS spreads wear across pages, and NOR flash is rated around 100 k erase cycles per sector.
- Order of magnitude: even 5 writes/s continuous for hours is fine for occasional parties, but not 24/7 for years.
- The brightness command carries a Unix timestamp, which suggests last-writer-wins state handling (probably for local versus cloud). **[G]**
- Practical rule: don't leave music mode running unattended for days.

**i) Cloud side effects.**
- **[G]** The lamp probably reports its new state to RainMaker after local changes. That's the 15–25 s lagged cloud state.
- A music session may therefore generate a burst of cloud updates. That's harmless for you, but it's the same chattiness that drives their DynamoDB bill.
- **Good interview question:** "Does the firmware debounce state reports to the cloud?"

## 4. Safe operating envelope (what the page enforces with "Lamp-safe limits")

| Situation | Limit |
|---|---|
| Unicast (Target = a lamp) | at least 50 ms between messages (≤20/s) |
| Group / All | at least 125 ms between messages (≤8/s) |
| Light Blink (segmented) | at least 250 ms apart |
| TTL | 3 (2 is enough for one room) |
| Useful visual rate | 2–5 distinct changes per second (200 ms fade) |

Evidence that these are conservative: msafar's party mode sends with gaps down to about 22 ms and works on his 6 lamps. **[K]**

## 5. What still isn't known (worth testing with the page)

1. **Does the lamp reply to anything?** Tick RX; normal commands are expected to get no reply.
2. **Does the lamp expose standard SIG lighting models** (0x1000 / 0x1300 / 0x1307) that would let us *read* the state? Check the model list in the key file.
3. **What exactly does Light Blink do?** Does it return to the previous state, and how long does it hold? Adjust `blink hold ms` until the virtual lamp matches the real one.
4. **Real fade time.** Compare the virtual lamp at 200 ms against the real one.

Sources:
- malpern field guide (`reference/more/malpern_oasis-lights-mac/site/pages/hardware.html` and `Research/`)
- LouisIV research (`reference/oasis-ambient-custom-component/research/`)
- msafar party mode (`reference/more/msafar024_oasis-lights/index.html`)
- ESP-IDF ESP-BLE-MESH Kconfig defaults (from general knowledge; not checked against Oasis's build)
