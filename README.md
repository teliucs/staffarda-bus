# Staffarda Bus

A simple web app that shows **live upcoming bus and tram arrivals** for selected **GTT (Torino) stops**, plus a map of every GTT stop.

The project was built to quickly check the next buses for the stops I actually use, without opening the full GTT website.

## Features

* **Orari**: live arrivals for my stops, grouped into collapsible sections (Andata, Ritorno, Misc), with a green dot on real-time (GPS) times
* **Mappa**: every GTT stop on a dark map centered on your position; tap one to see its number, address, walking distance and the live arrivals of all its lines
* Stop search on the map: by stop number, name or street
* **Saved stops**: save any stop from the map with the name you like, in Andata, Ritorno, Misc or **Preferite**; edit name and section with ✎, remove with ✕. They are stored only on that device, so everyone using the app has their own
* **Deviations**: the yellow `!` next to a line opens the full GTT notices, the skipped stops and a map of the stretch that is not served
* Auto-refresh every ~45 seconds and when you come back to the app
* Installable PWA: works offline with the last downloaded times; home screen shortcuts (long-press the icon) for Mappa and Orari on Android
* Static files only: no dependencies, no build step

## How it works

Everything runs in the browser from `index.html`. For each stop the app uses two data sources:

1. **[GPA](https://gpa.madbob.org) (primary)**: `https://gpa.madbob.org/query.php?stop=<STOP_ID>` returns real-time and scheduled arrivals.
   When a real-time arrival is within 3 minutes of a scheduled one, only the real-time one is kept.
2. **Arrivals Worker (fallback and alerts)**: used when GPA fails or doesn't answer within 5 seconds, and to read line deviation alerts.

Times are shown as absolute clock times (e.g. `12:53`) and buses that have already passed disappear automatically.

## Mappa

The **Mappa** tab shows every GTT stop (from zoom 15, so it stays fast) on a
[CARTO Dark Matter](https://carto.com/basemaps/) map, with street names on a separate, brightened layer.

* Grey-lilac dots: GTT stops · yellow dots: your stops (in any section) · blue dot: you
* 📍 re-centers on your position, which never leaves the device
* The search box finds stops by number (`549`), name (`porta nuova`) or street (`corso francia`;
  "via/corso/piazza" also match GTT's "V./C./P." abbreviations), nearest first

The CARTO API key in `index.html` (`CARTO_KEY`) is public by nature and restricted, on carto.com, to the
`teliucs.github.io` website. The free tier covers 5 million tile requests a month.

### Stop data

Stop positions come from `stops.json`, generated from the `stops.txt` file of GTT's
[GTFS feed](https://www.gtt.to.it/open_data/gtt_gtfs.zip) (format: `[palina, name, address, lat, lon]`).
To update it:

```
curl -LO https://www.gtt.to.it/open_data/gtt_gtfs.zip
unzip -o gtt_gtfs.zip stops.txt
python3 tools/build-stops.py stops.txt
```

Then bump the `CACHE` version in `sw.js`.

Stop data: GTT S.p.A. – Gruppo Torinese Trasporti ([gtt.to.it](https://www.gtt.to.it)), used under GTT's GTFS license (non-commercial use, with attribution).

## Saved stops

Stops saved from the map are kept in the browser's `localStorage` (`staffarda-bus:my-stops`), so they
belong to that device only and are lost if the browser data is cleared. Each one shows all its lines.
The **Preferite** section appears only when it has stops.

## Workers

Both workers are Cloudflare Workers. These GTT endpoints are undocumented and may change without notice.

### Arrivals Worker ([`worker-orari/`](worker-orari/))

`staffarda-bus-api` fetches the GTT arrivals page of a stop
(`https://www.gtt.to.it/cms/percorari/arrivi?palina=<STOP_ID>`), extracts the lines and the next
times from the HTML and returns JSON:

```
GET https://staffarda-bus-api.lorenzo-tegliucci.workers.dev/?stop=548
```

```json
[
  { "line": "15", "times": ["13:13", "13:24", "13:31"] }
]
```

Deviation alerts come back as entries whose `line` starts with the line number followed by the deviation text (e.g. `"15 deviata ..."`).

### Deviations Worker ([`worker/`](worker/))

`staffarda-bus-deviazioni` reads, for each line, the GTT line page and GTT's internal deviation service and returns:

* the full text of the line's notices (dates, times and the streets of the detour)
* when GTT publishes it, where the deviation starts and ends, the skipped stops and the
  geometry of the **stretch of the normal route that is not served** (GTT does not publish
  the detour path itself: that is only described in the notice text)

```
GET https://staffarda-bus-deviazioni.lorenzo-tegliucci.workers.dev/deviazioni?linea=55
```

Responses are cached for 5 minutes.

### Deploying

```
cd worker-orari   # or: cd worker
npx wrangler deploy
```

## PWA and offline

* `manifest.json` makes the app installable, with a maskable icon for Android, an `apple-touch-icon` for iOS and shortcuts to Mappa and Orari.
* `sw.js` caches the app shell and `stops.json`: the page is loaded network-first (falling back to the cache after 3 seconds or when offline), icons, manifest and `stops.json` cache-first. API requests and map tiles are not cached by the service worker.
* The last arrivals and alerts are saved in `localStorage`, so on launch the app shows them immediately ("Dati delle HH:MM") while fresh data loads. Data older than 2 hours is ignored.

If you change the icons, the manifest or `stops.json`, bump the `CACHE` version in `sw.js` so installed apps pick up the new files.

## Customizing stops

The stops everyone sees are in the `config` array at the top of the `<script>` in `index.html`.
Each stop has a name and one or more **GTT stop numbers (palina)**, each with the lines to show:

```js
// Single palina
{ name: '15 Poli', code: '549', show: ['15'] },

// Several paline merged into one card
{ name: 'Susa Casa', sources: [
    { code: '2668', show: ['55'] },
    { code: '3350', show: ['56'] },
  ]},
```

Stop numbers are shown on the map and on the official GTT website.

## Screenshots

<p>
  <img src="screenshots/app-preview.png" alt="Orari tab: live GTT arrivals grouped into Andata, Ritorno and Misc" width="420" />
  <img src="screenshots/deviazioni-preview.png" alt="Deviations view: full GTT notices, skipped stops and map of the unserved stretch" width="420" />
</p>

## Notes

This project is **not affiliated with GTT**.
It simply reads publicly available arrival information from their website and from the GPA service.

## License

GNU General Public License v3.0. See [LICENSE](LICENSE).
