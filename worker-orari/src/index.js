// Worker "orari" (staffarda-bus-api): legge la pagina degli arrivi di una palina GTT
// e restituisce le linee con i prossimi orari. L'app lo usa quando GPA non risponde
// e per gli avvisi di deviazione (righe la cui `line` inizia con "15 deviata ...").
//
// GET /?stop=548
// [{ "line": "15", "times": ["13:13", "13:24", "13:31"] }]

export default {
  async fetch(request) {
    const url = new URL(request.url);
    const stop = url.searchParams.get("stop");

    if (!stop) {
      return new Response(JSON.stringify({ error: "missing stop" }), {
        status: 400,
        headers: {
          "content-type": "application/json",
          "access-control-allow-origin": "*"
        }
      });
    }

    const gttUrl = `https://www.gtt.to.it/cms/percorari/arrivi?palina=${encodeURIComponent(stop)}`;

    const res = await fetch(gttUrl, {
      headers: {
        "user-agent": "Mozilla/5.0"
      }
    });

    const html = await res.text();
    const arrivals = parseArrivals(html);

    return new Response(JSON.stringify(arrivals, null, 2), {
      headers: {
        "content-type": "application/json",
        "access-control-allow-origin": "*"
      }
    });
  }
};

function parseArrivals(html) {
  const clean = html
    .replace(/\r/g, "")
    .replace(/<br\s*\/?>/gi, "\n")
    .replace(/<\/p>/gi, "\n")
    .replace(/<\/div>/gi, "\n")
    .replace(/<[^>]+>/g, " ")
    .replace(/&nbsp;/g, " ")
    .replace(/&amp;/g, "&");

  const lines = clean
    .split("\n")
    .map(x => x.replace(/\s+/g, " ").trim())
    .filter(Boolean);

  const arrivals = [];
  let currentLine = null;

  for (const row of lines) {
    if (row.startsWith("Route ") || row.startsWith("Linea ")) {
      currentLine = row
        .replace(/^Route\s+/, "")
        .replace(/^Linea\s+/, "")
        .replace(/\s*>>>\s*$/, "")
        .trim();
      continue;
    }

    if (!currentLine) continue;

    const times = extractTimes(row);

    if (times.length) {
      arrivals.push({
        line: currentLine,
        times
      });
      currentLine = null;
    }
  }

  return arrivals;
}

function extractTimes(text) {
  const matches = text.match(/\b\d{1,2}:\d{2}\b/g);
  return matches ? [...new Set(matches)] : [];
}
