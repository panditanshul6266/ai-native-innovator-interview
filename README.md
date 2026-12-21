# AI Native Innovator Interview

Five projects in one Python workspace. Run with Python 3.11+.

```sh
python app.py
```

Open http://localhost:8000. The navigation contains the five demos. Local data lives in data/.

## 1. Customer support
Create, look up, update and escalate tickets. The default mode uses deterministic rules. Set OPENAI_API_KEY to enable model tool calling through the Responses API. OPENAI_MODEL optionally selects the model. Model requests send customer messages to the API.

## 2. Stock news
Search TCS, Tata Consultancy or TCS.NS. The lookup combines LiveMint, Economic Times and syndicated search feeds. Results include timestamps, source links, short descriptions and heuristic sentiment. Feed availability varies.

## 3. Motion design
The finished 1920x1080 edit is in finished.mp4. It retains the original voiceover and adds animated chapter graphics and timed captions. transcript.json holds the timed captions. To render again, place the supplied source at data/avatar.mp4 and run:

```sh
python render_edit.py PATH_TO_FFMPEG
```

FFmpeg needs libass and libx264. Caption timing was generated with speech recognition and lightly corrected. Review the captions against the original before final submission.

## 4. Hiring
The responsive form validates candidate details, records UTC timestamps in SQLite and rejects duplicate emails. The local review endpoint is /api/applications. Public hosting remains to be configured. Use persistent storage for real submissions and review the privacy and retention requirements before launch. Set STUDIO_DATA_DIR to a persistent directory on your host and PORT to the host-provided port.

## 5. Financial news
The collector reads permitted LiveMint pages, respects robots.txt and pauses between requests. The archive stores article metadata and text in SQLite. Run python collect_mint.py for the daily sitemaps, then python extend_archive.py to extend the archive toward 500 articles. Run python vectors.py to build local feature-hashed embeddings. The chatbot combines full-text search and vector retrieval and returns linked excerpts, or says it does not know.

Review publisher licensing before distributing article text. The local archive was built with 500 articles and 1,633 indexed passages. The SQLite article text is excluded from Git pending publisher licensing review. Collect it on the machine running the chatbot.

## Tests
```sh
python -m unittest test_core -v
```

## Verification
Live TCS lookup returned 30 results during testing. The finished motion edit is 76.1 seconds. The public hiring deployment remains pending.
