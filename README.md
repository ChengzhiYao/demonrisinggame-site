# demonrisinggame.com

Static site for **Demon Rising** (Steam app 4753210, demo 4773470).

- Edit copy in `src/build.py`, layout in `src/page.html`, styles in `src/site.css`, hero animation in `src/hero.js`.
- Blog posts: add `posts/<YYYY-MM-DD-slug>.md` with the front-matter header (title, description, date, lang, image).
- Build: `python3 src/build.py` → writes `public/`. Commit `public/` too: Vercel serves it as-is (no build step).
