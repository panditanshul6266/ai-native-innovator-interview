# AI Native Innovator Interview

Five prototypes in one lightweight Python workspace. Run locally with Python 3.11+.

```sh
python app.py
```

Open http://localhost:8000. Data is stored in the local data directory. No external packages are needed for the web app.

## Projects

| Task | Implementation | Status |
| --- | --- | --- |
| 1. Customer support | Ticket creation, lookup, notes, escalation and dashboard. Optional model tool calling through the Responses API. | Local workflow implemented |
| 2. Stock news | Company aliases, recent syndicated news, source links, timestamps, headline deduplication and sentiment. | Live RSS dependency |
| 3. Motion design | FFmpeg renderer using the original video and editable timed overlay cues. | Rendering template; source and timing need completion |
| 4. Hiring | Responsive interest form, validation, timestamped SQLite storage and duplicate email prevention. | Local implementation |
| 5. Financial news | Sitemap collector, robots checks, rate limiting, SQLite full-text index, extractive grounded answers and article links. | Pipeline implemented; archive needs collection |

## Support model

Without a key, the support desk uses deterministic rules. For model-driven tool calls, set OPENAI_API_KEY in your environment before starting the app. OPENAI_MODEL optionally selects a model. Model requests send the support message to the API. The demo stores tickets by customer email and ticket ID. A production service needs authenticated customer identity and an operator-only dashboard.

## Stock news

Try TCS, Tata Consultancy or TCS.NS. The integration uses Google News RSS to discover articles from multiple publishers. Network limits may block requests. Summaries currently use the headline and sentiment is heuristic. Story deduplication is based on normalized headlines.

## Motion video

Install FFmpeg with drawtext support. Download the supplied video to data/avatar.mp4 if the source is accessible. Edit timeline.json with objects containing start, end (seconds), and text, synchronized to the actual voiceover. Run

```sh
python video.py --input data/avatar.mp4 --output data/finished.mp4
```

The renderer preserves the original audio and exports 1920x1080. The supplied URL returned HTTP 403 during development, so no finished video or verified timing is included. Font path in video.py targets Windows and may need adjustment on other systems.

## Financial archive

Choose a publisher sitemap that permits collection. The collector respects robots.txt, waits at least one second between requests and skips duplicate URLs. Review the publisher's terms before collection. Use a sitemap containing article URLs.

```sh
python collect.py https://YOUR-PERMITTED-PUBLISHER/sitemap.xml --limit 500 --delay 1.5
```

The index uses SQLite FTS5 and overlapping text chunks. Answers quote relevant passages and link to their sources. The current implementation is lexical retrieval and extractive answering. It does not use embeddings. No 500-article corpus is bundled. Collection depends on publisher access and page structure.

## Hiring

Submissions are saved to data/app.sqlite with UTC timestamps. GET /api/applications exposes the local review list. The demo binds to localhost. Public deployment needs a hosting service, authenticated review access, privacy notice, retention policy and abuse controls. The form has not been publicly deployed.

## Tests

```sh
python -m unittest test_core -v
```

## Demo flow

1. Submit an order issue, note its ticket ID, then request a human with that ID.
2. Search TCS and inspect source links when the feed is available.
3. Explain the editable video timeline and original-audio export.
4. Submit a sample hiring form and inspect the local application records.
5. After collecting articles, ask a question and inspect the linked passages.

Runtime data, credentials and video files are excluded from Git.
