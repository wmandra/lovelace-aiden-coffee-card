# Aiden Coffee Card

A Home Assistant dashboard card for the [Fellow Aiden](https://fellowproducts.com/products/aiden-precision-coffee-maker)
coffee brewer. It shows the brewer's state, brew progress, the current profile,
the next scheduled brew, and a start button for an instant brew. It uses the
entities of the Fellow Aiden Home Assistant integration (a HACS custom
integration); this card does not talk to the brewer itself.

> **Status:** early release. Options may change between versions.

## Features

- A state pill: ready, brewing, paused, cleaning (including rinsing) and offline
  (no cloud connection). When there is a problem the pill names it (Missing
  water or Brew error, with "+1" if both are on).
- A fixed height: the card reserves a place for every item that is switched on,
  so it is the same height in every state (see [Fixed height](#fixed-height)).
- Brew progress: the brew phase sensor (bloom, ten pulses, finish) drives a
  12-step progress bar along the bottom edge of the header, with the phase in
  the header's second line. A plain `brewing` phase shows an unlabeled bar, and a
  paused brew holds its last position.
- Current profile, basket, next scheduled brew (Today, Tomorrow, weekday, or
  date), instant brew water, and last brew time and duration.
- Chips while they matter: heater on, pump running, lid open, firmware update
  available. They stay on one line; those that do not fit become "+N".
- A start button for an instant brew, with an inline confirmation. It can be
  switched off completely for a read-only card.
- Three layouts: a full card, a compact row, and a wide card that lays the items out side by side.
- Optional `only_when_active`: hide the card while the brewer is ready.
- Finds the entities for you from the device or an entity prefix, with
  per-entity overrides.
- Colors accept CSS values or bare theme names (`red`, `primary`).
- Card-level tap, hold and double-tap actions (more-info by default).
- Follows the theme; no card_mod needed. Live preview in the card picker (it finds your brewer by itself). Visual editor support, with Behavior, Show, Entity overrides, Size and spacing and Interactions as collapsible sections.

## Requirements

The Fellow Aiden integration, which provides sensors, binary sensors, a
calendar and a start button for each brewer. The card reads the entities listed
under [Entity roles](#entity-roles). Any that you have disabled are skipped.

## Installation

### HACS (custom repository)

1. In HACS, add `https://github.com/wmandra/lovelace-aiden-coffee-card` as a
   custom repository with the dashboard (frontend) category.
2. Install **Aiden Coffee Card** and reload the browser.

### Manual

1. Copy `lovelace-aiden-coffee-card.js` into your `config/www/` folder.
2. Add it as a dashboard resource of type *JavaScript module*:
   `/local/lovelace-aiden-coffee-card.js`.

## Configuration

Minimal (finds the brewer when there is only one):

```yaml
type: custom:aiden-coffee-card
```

With an entity prefix and a compact row:

```yaml
type: custom:aiden-coffee-card
entity_prefix: kitchen_aiden
name: Coffee
layout: compact
confirm: true
```

### Options

| Option | Default | Description |
| --- | --- | --- |
| `entity_prefix` | none | The part between the domain and the role, for example `kitchen_aiden` for `sensor.kitchen_aiden_brew_phase`. |
| `device_id` | none | The Aiden device. Entities are found by name from the device's entities. |
| `name` | `Aiden` | Heading. |
| `layout` | `full` | `full`, `compact` or `wide`. `wide` shows the same items as `full`, each still switched by its `show` option, as boxes in a row that wraps by the card's own width (up to four across, down to one). Brew progress, chips, warnings and the start button work as in `full`. |
| `only_when_active` | `false` | Hide the card while the brewer is ready. |
| `control` | `true` | Show the start button. `false` makes the card read-only. |
| `confirm` | `true` | Ask before starting a brew. |
| `show.profile`, `show.basket`, `show.next_brew`, `show.instant_water`, `show.chips`, `show.last_brew`, `show.firmware` | `true` | Show or hide each item. |
| `next_brew_as_given` | `false` | Read the next brew's clock time as given and ignore its time zone offset. See the note below. |
| `width` | full width | A number of pixels or a CSS length such as `70%`. Never wider than the space the card is in. |
| `height` | follows the layout | A number of pixels or a CSS length, or `auto` to fit the content. With a number or length the card is exactly that tall and anything that does not fit is clipped, never scrolled. |
| `margin` | none | A number of pixels or one to four CSS lengths, for example `"0 30% 0 0"` or `"0 auto"` (centers a narrower card). Percentages are of the space the card is in. Negative values are allowed. |
| `padding` | `16px` | A number of pixels or one to four CSS lengths. |
| `labels` | see below | Text for a state or phase, for example `ready: Bereit` or `bloom: Bloom`. |
| `entities` | none | Override a role with an entity id. |
| `tap_action`, `hold_action`, `double_tap_action` | more-info on tap | Actions for the header. The default opens the brew phase sensor. |
| `conditions` | none | Change any option while the screen matches (see Screen conditions). |
| `colors` | theme colors | `ready`, `brewing`, `attention`, `cleaning`, `offline`, `icon`, `accent`, `secondary`. |

If more than one source is given, an `entities` override wins, then
`entity_prefix`, then `device_id`. With none of them the card uses the first
`sensor.*_brew_phase` it finds.

### Size and spacing

`width`, `height`, `margin` and `padding` work the same at every screen width
unless a screen condition changes them (below). A bad value is a configuration
error that names the option.

### Screen conditions

`conditions` changes any option while the screen matches. Each entry needs
`condition: screen`, at least one of `min_width`, `max_width` (pixels or a CSS
length) and `media_query` (combined with `and`), and `options`. Every condition
that holds is applied in order, later ones win, and the card follows the window
live (resizing, rotating).

```yaml
type: custom:aiden-coffee-card
layout: wide
height: 160
padding: 25px 15px
conditions:
  - condition: screen
    max_width: 767
    options:
      height: auto
      padding: 16px
      show: { last_brew: false }
```

`show`, `labels`, `colors` and `entities` merge into the card's own values (so
`show: { last_brew: false }` changes only that item); every other option, such
as `layout`, `height` or `tap_action`, replaces it. `type` and `conditions`
cannot be set inside a condition. A condition that makes the card invalid is a
configuration error that names the condition. The visual editor has a
Conditions panel (YAML).

```yaml
type: custom:aiden-coffee-card
entity_prefix: kitchen_aiden
height: auto
margin: "0 30% 0 0"
padding: "10px 16px 16px"
```

### Entity roles

| Role | Entity (suffix) |
| --- | --- |
| `brew_phase` | `sensor.<prefix>_brew_phase` |
| `brewing` | `binary_sensor.<prefix>_brewing` |
| `cleaning` | `binary_sensor.<prefix>_cleaning` |
| `rinsing` | `binary_sensor.<prefix>_rinsing` |
| `brew_error` | `binary_sensor.<prefix>_brew_error` |
| `missing_water` | `binary_sensor.<prefix>_missing_water` |
| `cloud` | `binary_sensor.<prefix>_cloud_connection` |
| `heater`, `pump`, `lid` | `binary_sensor.<prefix>_heater`, `_pump`, `_lid` |
| `firmware` | `binary_sensor.<prefix>_firmware_update_available` |
| `profile`, `basket` | `sensor.<prefix>_current_profile`, `_basket` |
| `next_brew` | `sensor.<prefix>_next_scheduled_brew` |
| `instant_water` | `sensor.<prefix>_instant_brew_water` |
| `last_brew_time`, `last_brew_duration` | `sensor.<prefix>_last_brew_time`, `_last_brew_duration` |
| `schedule` | `calendar.<prefix>_brew_schedule` |
| `start_button` | `button.<prefix>_start_instant_brew` |

### States

The state pill follows this order: offline (cloud connection off, or the brew
phase and brewing sensors unavailable), attention (brew error or missing
water), cleaning (cleaning or rinsing), paused, brewing, then ready. In the
attention state the pill shows the cause instead of a label. The start
button appears only while the state is ready. Default labels are Ready,
Brewing, Paused, Cleaning and Offline, and Missing water or Brew error for a problem; phases show as Bloom,
Pulse 1 to Pulse 10 and Finishing.

### Fixed height

The card never grows or shrinks with the brewer's state. What it reserves comes
from the options and from which entities exist, never from the state:

- **Header:** name, a second line (the basket, or the brew phase while
  brewing) and the pill. The progress bar is drawn over the header's bottom
  edge, so it takes no space of its own.
- **Items:** one place each for profile, next brew, instant brew water and last
  brew, for each item that is shown and whose entity exists. A value that is
  unknown shows as a dash. In `wide` the places are boxes in a grid that wraps
  by the card's width; in `full` they are a profile box and a box of lines.
- **Chips row:** one line, reserved while `show.chips` or `show.firmware` is on
  (not in `compact`).
- **Action row:** one line, reserved while `control` is on. It holds the Start
  button, the confirmation, or a note ("Cleaning in progress", "Aiden is
  offline", "Fix the issue to start a brew"). It is empty while brewing.
- **`compact`:** one row. The Start button keeps its place while hidden, and
  asking for confirmation happens in place (the second line asks, and the
  button becomes Start and Cancel).

The `height` option still overrides all of this.

### Notes

- The card starts a brew only through the integration's instant brew button and
  has no brew settings. The instant brew water amount is display only.
- The next scheduled brew's time arrives with a UTC offset. If your schedule
  shows the right clock time but the card is off by your offset, set
  `next_brew_as_given: true`.
- Brew progress comes from the phase names, not from a timer, so the bar steps
  rather than moving smoothly.

## Development

Syntax check and browser tests (stubbed Home Assistant, headless Chromium):

```sh
node --check lovelace-aiden-coffee-card.js
pip install playwright
playwright install chromium
python tests/test_card.py
```

## License

[MIT](LICENSE)

---

Developed with the assistance of Claude.ai.
