# War Effort One

Static site of John G. Phillips's book. Open `site/index.html`, or upload the `site` folder to any static host.

- `verses.txt`: transcriptions, dates and picture descriptions. Edit this, then run `python3 build.py`.
- `style.css`: the design (copied into `site` by the build).
- `prepare_images.py`, `extract_lettering.py`: how the images were made from the photos (need Pillow and numpy; only rerun if the photos change).
