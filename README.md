<p align="center">
  <img src="media/icon.png" width="112" height="112" alt="Magnar logo: a pale letter M on red, above a black belt with a knot" />
</p>

<h1 align="center">Magnar</h1>

<p align="center">
  <img src="https://img.shields.io/badge/JavaScript-ES_Modules-F7DF1E?style=for-the-badge&logo=javascript&logoColor=F7DF1E&labelColor=20232A" alt="JavaScript ES modules" />
  <img src="https://img.shields.io/badge/three.js-0.162-EFE5D2?style=for-the-badge&logo=threedotjs&logoColor=EFE5D2&labelColor=20232A" alt="three.js 0.162" />
  <img src="https://img.shields.io/badge/Cloudflare-Workers-F38020?style=for-the-badge&logo=cloudflare&logoColor=F38020&labelColor=20232A" alt="Cloudflare Workers" />
  <img src="https://img.shields.io/badge/Durable_Objects-SQLite-F38020?style=for-the-badge&logo=sqlite&logoColor=F38020&labelColor=20232A" alt="Durable Objects with SQLite" />
  <img src="https://img.shields.io/badge/Node.js-22.19%2B-5FA04E?style=for-the-badge&logo=nodedotjs&logoColor=5FA04E&labelColor=20232A" alt="Node.js 22.19 or newer" />
</p>
<p align="center">
  <img src="https://img.shields.io/badge/Pi_SDK-2.0-C93A22?style=for-the-badge&labelColor=20232A" alt="Pi SDK 2.0" />
  <img src="https://img.shields.io/badge/Live_fights-Rollback_over_WebSocket-74BD9B?style=for-the-badge&labelColor=20232A" alt="Live fights with rollback over WebSocket" />
  <img src="https://img.shields.io/badge/Tests-42_passing-1F6FEB?style=for-the-badge&labelColor=20232A" alt="42 tests passing" />
  <img src="https://img.shields.io/badge/Code-MIT-CFA368?style=for-the-badge&labelColor=20232A" alt="Code under the MIT license" />
</p>

<p align="center"><strong>The belt around your waist shows how good you are.</strong></p>

<p align="center">
  A one-on-one 3D martial arts fighter for Pi Browser. Two people fight live, phone against phone.<br />
  Win ranked fights to go from the white belt to the black belt.
</p>

<p align="center">
  <a href="https://magnar.deadletter.workers.dev">Play now</a> ·
  <a href="https://youtu.be/ZA2hMbKKLV4">Watch the video (2:04)</a> ·
  <a href="#for-judges">For judges</a> ·
  <a href="#how-it-works">How it works</a> ·
  <a href="#architecture">Architecture</a> ·
  <a href="#getting-started">Getting started</a> ·
  <a href="#license">License</a>
</p>

<p align="center">
  <a href="https://youtu.be/ZA2hMbKKLV4"><img src="media/cover.jpg" width="820" alt="The Magnar video: a live fighting game, made for Pi Browser" /></a>
</p>

<p align="center">
  <img src="media/screens.jpg" alt="Four screens of the game: the home screen with Vara, choosing a fighter, a fight between Korr and Kesh, and the shop" />
</p>

## For judges

### See it in one minute, in any browser

No Pi Browser, account, wallet or second person needed. On a phone, hold it sideways.

1. Open **[Magnar](https://magnar.deadletter.workers.dev)**. The first visit downloads about 11 MB, and you can start before all of it is here.
2. Tap the fighter. Each one greets you in their own way.
3. Tap **Fight**, choose a fighter and a rival, then **Start fight**.
4. Tap **Hit** four times for your first named combo. When the rival is dazed, get close and use **Fury** for the finishing move.

| | Phone | Keyboard |
| --- | --- | --- |
| Walk, duck | Left thumb | `A` `D`, `S` |
| Hit, smash | **Hit**, **Smash** | `J`, `K` |
| Block, jump | **Block**, **Jump** | `L`, `W` |
| Fury, when it is full | **Fury** | `Space` |
| Burst in, or hop back past a blow | Push the thumb the same way twice | Tap `A` or `D` twice |

### Fight a friend live, without Pi

You need two devices. Any browser works.

| Step | Where | Do this | You should see |
| --- | --- | --- | --- |
| 1 | Device A | Open **https://magnar-test.deadletter.workers.dev**, tap **Friend** and make a room | A code of five signs, and a link to share |
| 2 | Device B | Open the link, or tap **Friend** and type the code. Pick a fighter and join | Both fighters face each other |
| 3 | Both | Fight | The same fight on both screens |
| 4 | Device B | Close the page in the middle of a fight | Device A can still finish: the computer takes over |

### Test it with Test Pi

You need Pi Browser and a Pi wallet switched to **Testnet** with some Test Pi. Open **https://magnar3943.pinet.com**.

1. Tap **Sign in with Pi** on the home screen.
2. Win a fight. You earn jade, and the day's tasks fill up.
3. Open the **Shop**, pick an item and pay with Test Pi or with jade.
4. Tap **Ranked** to fight for your belt.

The Mainnet app is at **https://magnar9460.pinet.com** in Pi Browser. **Payments there use real Pi** and can't be sent back. Fighting, belts and the leaderboard are free. See [what is tested](#what-is-tested) for what is switched on today.

---

## Contents

- [Overview](#overview)
- [How it works](#how-it-works)
- [Can Pi buy a win?](#can-pi-buy-a-win)
- [What is tested](#what-is-tested)
- [Architecture](#architecture)
- [Pi integration](#pi-integration)
- [Technology stack](#technology-stack)
- [Getting started](#getting-started)
- [Configuration](#configuration)
- [HTTP and WebSocket reference](#http-and-websocket-reference)
- [Development and validation](#development-and-validation)
- [Deployment](#deployment)
- [Repository structure](#repository-structure)
- [Data handling](#data-handling)
- [Known limits](#known-limits)
- [Contributing](#contributing)
- [License](#license)
- [Third-party notices](#third-party-notices)

## Overview

Most games on a phone let you fight a list of numbers. Magnar lets two people fight each other, at the same moment, with nothing to install.

| Capability | What it does |
| --- | --- |
| Live fights | Two phones play the same fight. Each one shows your own blow at once and corrects itself when the rival's press arrives |
| Four fighters | Korr hits hard, Sefa kicks from far, Kesh strikes long and straight, Vara leaps in close. Each has four named combos, an entrance and a finishing move |
| Cloth that tears | Robes soften blows until they tear. Where they are gone, blows hurt more |
| Belts | Eight of them, white to black. Everybody can see yours on your fighter |
| Two leagues | **Open**: gear counts. **Even**: nobody's gear counts |
| Shadow fights | If nobody is looking for a rival, you fight the computer with a real player's fighter, belt and gear. The screen says that it is a shadow |
| Gear | Weapons, armour, skills, boosts and colours. Each item shows what it gives **and** what it costs you |
| Coming back | Three tasks a day, extra jade for the first win of the day, and a new season every 28 days |
| Living fighters | They blink, breathe, look at each other and show pain. An announcer calls the fight |

**Jade** is what you earn by fighting. It can't be bought, and it can't be turned into Pi. All prices are in Pi or jade.

The name is Old Norse: *magn*, strength, and *herr*, warrior. Say MAG-nar.

## How it works

**A live fight**

1. **Meet.** Send a friend the code, or tap **Ranked** and the server looks for someone with about your points.
2. **Start the same.** Both phones get the same starting number, fighters and gear.
3. **Press.** Only button presses travel, never positions or damage. Your own press acts after 3 steps of 1/60 second.
4. **Guess and correct.** The rival's press is guessed until it arrives. If the guess was wrong, the phone goes back up to 14 steps and plays forward again.
5. **Agree.** Torn cloth, a daze, the finishing move and the end show only when both phones are sure of them.
6. **Check.** At the end both phones send a number worked out from the whole fight. The two must match.

**A belt**

1. Everybody starts at 1000 points with a white belt.
2. The winner takes points from the loser. Beating someone above you is worth more.
3. **The server plays the fight again** from the button presses before any point or jade is given. The phone's word is not enough.
4. The same two people count for points four times a day at most, so friends can't push each other up.
5. A new season moves everyone halfway back to the start.

## Can Pi buy a win?

It can help a little, and we measured how much. Two computer fighters of the same skill fought many times, one with the strongest full set at the top level and one with nothing.

| League | Wins for the one with full gear |
| --- | --- |
| Open | 55 to 58 of 100, depending on how well they play. **58 is our limit**, and a test checks it |
| Even | No help. Weapons, armour and skills are switched off |

- Everything that changes a fight can also be won by playing.
- Every item takes something away. The long staff reaches further, but each blow starts later.
- Nothing random is sold. You see the item on your own fighter before you pay.
- Nothing is ever paid out in Pi.

## What is tested

State on 28 December 2026.

| Part | Result |
| --- | --- |
| Rules of accounts, belts, jade and payments | 32 tests pass: wrong payer, wrong amount, wrong network, repeated reports |
| Two phones, one fight | 10 tests pass, with long distances and bad lines between them |
| Named combos | 192 of 192 come out, for every fighter against every other |
| Live fight between two browsers, over the internet | Same winner and the same torn cloth on both. 60 pictures a second on a computer. Less than 1% of the time was spent waiting |
| Leaving, a third phone, a locked phone, a bad line | Pass on a computer |
| Gear | At most 58 wins of 100 for full gear against none |
| Sign-in and shop | Pass against a **pretend** Pi on a computer: buying, stopping a payment, upgrades and boosts |
| Pi sign-in and payment with Test Pi | Works in Pi Browser: signed in and bought an item on December 28, 2026. The payment was slow, so the steps after it were shortened that day. The new speed is not measured yet |
| Payment with real Pi | **Not tested yet** |
| Announcer and the end of a fight | Pass: every line is heard, none cuts off another, and each word is on screen while it is said |
| Speed on real phones | Not measured yet |

## Architecture

```mermaid
flowchart LR
    A["Phone A<br/>runs the whole fight"] <-- "presses" --> Room[("Room<br/>one per fight")]
    B["Phone B<br/>runs the whole fight"] <-- "presses" --> Room
    A -- "HTTPS" --> Worker["Cloudflare Worker"]
    B -- "HTTPS" --> Worker
    Worker --> Hall[("Hall<br/>accounts, belts, finding a rival")]
    Worker --> Pay[("Payments<br/>one per payment")]
    Room -- "plays the fight again,<br/>then sends the result" --> Hall
    Pay -- "hands over the item" --> Hall
    Pay <--> Pi["Pi Platform API"]
    Pay -- "read the transaction" --> Chain["Pi's public chain"]
```

| Part | Responsibility |
| --- | --- |
| **Phone** | Runs the rules, draws the fight, plays the sound |
| **Worker** | Serves the game, checks Pi sign-in and passes each request to the right object |
| **Room** | Seats two phones, passes presses along, keeps them, and plays a counted fight again at the end |
| **Hall** | Holds accounts, jade, gear, points and the leaderboard, and brings rivals together |
| **Payments** | Holds one payment and handles one step at a time |

**Choices that matter**

- **One set of rules.** [`sim.js`](src/sim.js) has no pictures, sound or clock. The same presses always give the same fight on every phone and on the server.
- **Little data in a fight.** A press is two bytes a step, sent in small groups.
- **The server never decides a blow.** So a far-away server doesn't slow your own hands.
- **One list of gear.** [`gear.js`](src/gear.js) is read by the rules, the picture, the shop and the server, so they can't disagree about a price.
- **It loads in parts.** Your fighter, the court and the menu come first, the rest while you look around. A phone keeps the parts for a year.

## Pi integration

| Pi feature | How Magnar uses it | Code |
| --- | --- | --- |
| Sign-in | Only after a tap, and only inside Pi Browser. The server confirms every access token with Pi's `/v2/me` | [`club.js`](src/club.js), [`worker.js`](server/worker.js) |
| User-to-app payment | Weapons, armour, skills, upgrades, boosts and colours | [`club.js`](src/club.js), [`pay.js`](server/pay.js) |
| Public chain | The transaction must name the same payer, amount and receiver as Pi's own record | [`pay.js`](server/pay.js) |
| Unfinished payments | Finished the next time the person signs in | [`club.js`](src/club.js) |
| PiNet | Opens the game inside Pi Browser | [`wrangler.live.jsonc`](wrangler.live.jsonc) |

```mermaid
sequenceDiagram
    participant P as Player's phone
    participant S as Magnar server
    participant Pi as Pi Platform
    participant C as Pi's public chain
    P->>Pi: Create payment for one item
    P->>S: Approve this payment
    S->>Pi: Read the payment
    Note over S: Check payer, item, amount and network
    S->>Pi: Approve
    P->>Pi: Player approves in the wallet
    P->>S: Here is the transaction
    S->>Pi: Complete, then read it again
    S->>C: Read the same transaction
    Note over S: Both must agree on payer, amount and receiver
    S-->>P: The item is yours
```

The server decides from the answers of Pi and the chain, and never trusts the phone.

- **Counted once.** Reporting the same payment again changes nothing.
- **Refused before you pay.** You can't pay for something you own, or for a level before the one below it.
- **The price is written down at approval.** A later price change can't spoil a payment under way.
- **Playing needs no sign-in.** Visitors outside Pi Browser never meet Pi's sign-in.

## Technology stack

| Area | Technology |
| --- | --- |
| Picture | three.js 0.162 with shaders written for this game |
| Movement | Recorded human movement from the CMU library, blended in code |
| Screens | Plain JavaScript, HTML and CSS, with no framework |
| Sound | Web Audio: real recordings, one music track and an announcer |
| Live connection | WebSockets, with rollback written for this game |
| Server | Cloudflare Workers |
| Storage | Durable Objects with SQLite |
| Sign-in and payment | Pi SDK 2.0, the Pi Platform API and Pi's public chain |
| Build | esbuild, in one small script |
| Tests | Node.js test runner, and Chrome driven without a test framework |

## Getting started

### Requirements

- **Node.js 22.19** or newer, with npm
- Git

### Install and check

```sh
git clone https://github.com/ELLA0VICTOR/magnar.git
cd magnar
npm ci
npm test
```

The tests are free and need no keys. You should see `pass 42`, `fail 0`, and `named combos tried 192 did not come out 0`.

### Run it

```sh
npm run build
npx wrangler dev
```

Open the address it prints, usually **http://localhost:8787**. Solo fights and **Friend** work straight away. Open two windows to fight yourself.

Belts and the shop need Pi. To try them without real Pi, see [Development and validation](#development-and-validation).

## Configuration

**Secrets** go in `.dev.vars` on your computer, and in Cloudflare secrets online. Copy [`.dev.vars.example`](.dev.vars.example) to start.

| Name | Purpose |
| --- | --- |
| `PI_NETWORK_API_KEY` | Approves and completes payments. Without it, buying with Pi is switched off and everything else works |
| `VALIDATION_KEY` | Proves to Pi that you own the web address |

**Settings** are in [`wrangler.jsonc`](wrangler.jsonc) for Testnet and [`wrangler.live.jsonc`](wrangler.live.jsonc) for Mainnet.

| Name | Testnet | Mainnet | Purpose |
| --- | --- | --- | --- |
| `PI_NETWORK` | `testnet` | `mainnet` | The Pi network a payment must come from |
| `PI_PAGE` | PiNet address | PiNet address | Where the game opens in Pi Browser. Switches sign-in on |
| `CHAIN` | Testnet address | Mainnet address | Pi's public chain |

Items, prices, levels and belts are in [`gear.js`](src/gear.js). Jade, tasks and seasons are at the top of [`house.js`](server/house.js).

## HTTP and WebSocket reference

| Route | Who | Purpose |
| --- | --- | --- |
| `GET /api/config` | Anyone | Network, and whether sign-in and payments are on |
| `POST /new` | Anyone | Makes a room code for a friend |
| `GET /room/:code` | Two phones | The live line of one fight |
| `POST /api/board` | Anyone | The top 100 of a league |
| `POST /api/me`, `/wear`, `/buy` | Player | Reads the account, changes gear, buys with jade |
| `POST /api/start`, `/end` | Player | Starts a counted fight, and hands in its presses |
| `POST /api/pass` | Player | A ticket that lets one person into one room, once |
| `GET /find` | Player | Waits for a rival in the ranked league |
| `POST /api/forget` | Player | Deletes the account |
| `POST /api/pi/enter`, `/approve` | Pi sign-in | Signs in, and approves a payment |
| `POST /api/pi/complete` | No sign-in | Finishes a payment that Pi itself confirms, for the person who made it |
| `POST /note` | The game | Speed numbers for the server's log |
| `GET /validation-key.txt` | Anyone | Proves ownership of the address to Pi |

Requests from other websites are refused.

## Development and validation

| Command | Purpose |
| --- | --- |
| `npm test` | Rules of the line, accounts, belts and payments, and every named combo |
| `npm run build` | Makes `dist/` |
| `node tests/server.mjs http://localhost:8787` | Pretend phones fight through a running server |
| `node tests/live.mjs http://localhost:8787 fights` | A live fight between two Chrome windows. Also `leave`, `third`, `away`, `touch`, `load`, `solo` |
| `node tests/gear.mjs full` | Can gear buy a win? |
| `node tests/balance.mjs` | Length of fights, comebacks, and whether one button can win |
| `node tests/front.mjs korr` | Does the fighter stand and bow straight on the home screen? |

The browser tests expect Chrome at its usual place on Windows. Elsewhere, set `CHROME` to its path.

**To try belts and the shop without Pi,** start the pretend Pi and point the game to it. The pretend Pi only works on your own computer.

```sh
node tests/pretend-pi.mjs 8799

# In a second terminal
npx wrangler dev --port 8788 --var PI_API:http://127.0.0.1:8799 --var CHAIN:http://127.0.0.1:8799 --var PI_NETWORK_API_KEY:pretend

# In a third terminal. Also: solo, ranked, shadow, leave
node tests/club.mjs shop
```

## Deployment

Testnet and Mainnet are two separate Workers with separate storage. Each needs its own Pi app, web address and secrets.

```sh
npm run build

# Testnet
npx wrangler deploy
npx wrangler secret put PI_NETWORK_API_KEY
npx wrangler secret put VALIDATION_KEY

# Mainnet: the same commands with this added
npx wrangler deploy -c wrangler.live.jsonc
```

Change `name` and `PI_PAGE` in both settings files to your own before you deploy.

## Repository structure

```text
magnar/
├── src/
│   ├── sim.js                The rules of a fight, and the computer fighter
│   ├── net.js                Two phones, one fight: guess, correct, stay level
│   ├── online.js             The line to the other phone
│   ├── game.js               Thumbs, keys and the clock around a fight
│   ├── view.js               Arena, light, camera, blood and sparks
│   ├── actor.js, fighter.js  Turn the rules into a moving body
│   ├── solid.js, arms.js     Keep bodies apart, and carry weapons
│   ├── show.js               Entrances, greetings and finishing moves
│   ├── court.js              The mountain temple court
│   ├── ui.js, ui.css         Every screen outside the fight
│   ├── gear.js               Items, prices, levels and belts
│   ├── club.js               Pi sign-in and payment on the phone
│   └── sound.js              Blows, crowd, music and announcer
├── server/
│   ├── worker.js             Routes, Pi sign-in checks and rooms
│   ├── hall.js               The object that holds accounts and finds rivals
│   ├── house.js              Rules of points, jade, tasks and seasons
│   └── pay.js                Payment rules, the Pi client and the public chain
├── data/                     Finished fighters, movement, pictures and sound
├── tools/                    Python that made the fighters, court and sound
├── tests/                    Every check named above
├── media/                    Pictures for this page
├── pages/                    Privacy and terms
├── build.mjs                 Makes the page and its parts
├── wrangler.jsonc            Testnet settings
├── wrangler.live.jsonc       Mainnet settings
├── CREDITS.md                Every source and licence
└── LICENSE
```

The files in `tools/` are here to show how the art was made. They need Blender, MakeHuman and the CMU recordings, and use folders of the computer they ran on.

## Data handling

- **Without signing in,** nothing about you is kept in an account. Settings stay in your browser.
- **An account** keeps your Pi username, the app's user number, points, wins, jade, tasks, what you own and what you wear.
- **The leaderboard** shows the username, belt, points, wins and favourite fighter of people who have fought.
- **Payment records** keep the username, app user number, item, amount, payment number and transaction number.
- **Button presses** of a counted fight are used to play it again. They are not kept in the account.
- **The server's log** gets speed numbers, the phone's model and screen size, and four random signs that tell two phones apart. It gets no names.
- **Delete account,** in Settings, removes the account and signs out every device. Payment records stay, so that a payment can't count twice.

## Known limits

- Cloudflare's rooms don't run everywhere. Two phones in West Africa most likely talk through Europe. On a very long line the picture corrects itself more often, and on a bad one it waits.
- The game runs on a free plan that has room for about 950 minutes of live fighting a day at most. Solo fights use almost none of it.
- With few players, most ranked fights will be against shadows. Shadows can't lift you further than the start of the blue belt.
- Older phones may need **Settings**, **Graphics**, **Light**.
- A purchase in Pi can't be sent back by the game.
- Prices may still change.

## Contributing

1. Create a branch for your change.
2. Put every decision about a fight in `src/sim.js`, and every item in `src/gear.js`.
3. Keep `src/sim.js` free of `Math.random`, clocks and anything two phones could work out differently.
4. Run `npm test` before you open a pull request. After a change to gear, run `node tests/gear.mjs full` too.
5. Add new art or sound only if its licence allows a commercial app, and list it in `CREDITS.md`.
6. Keep keys and `.dev.vars` out of the repository.

## License

The code is released under the [MIT License](LICENSE). Music, sounds, recorded movement, fonts and icons keep their own licences, listed in [CREDITS.md](CREDITS.md).

Copyright © 2026 Magnar contributors.

## Third-party notices

- Music: "Simulacra" by Scott Buckley, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), www.scottbuckley.com.au. Cut into loops and levelled for the game.
- The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.
- Bodies start from [MakeHuman](https://github.com/makehumancommunity/makehuman)'s CC0 shapes.
- [Reggae One](data/fonts/reggaeone-OFL.txt) and [Zen Kaku Gothic New](data/fonts/zenkakugothicnew-OFL.txt), under the SIL Open Font License.
- [Lucide](data/icons/LICENSE.txt) icons, ISC licence. [three.js](https://github.com/mrdoob/three.js) and [fflate](https://github.com/101arrowz/fflate), MIT.
- The announcer's lines are ours, spoken by an ElevenLabs voice.
- Every sound with its author is in [CREDITS.md](CREDITS.md).
- Magnar is an independent project. Pi Network does not run or endorse it.
