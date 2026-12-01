# The Market Desk by Nick: how the new site works

The site is built from two data files by one script. Nothing else needs editing day to day.

## Folders

| Path | What it is |
|---|---|
| `data/editions.json` | Every daily edition (Dubai and Abu Dhabi). Same fields as the old site. |
| `data/launches.json` | The upcoming launches list and its "updated" date. |
| `src/static/reports/` | The PDF for each edition. |
| `src/static/launch-img/` | One image per launch. |
| `src/static/site.css`, `site.js` | The design and the form behaviour. |
| `build.py` | Turns the data into the website. |
| `site/` | The finished website. This is the folder that goes to Netlify. |
| `site-current/` | A copy of the old live site, for reference only. |

## Add a new edition

1. Add the edition to `data/editions.json` with the same fields as the others (`city`, `date`, `datelong`, `badge`, `badge_d`, `title`, `take`, `kpis`, `wide_t`, `wide_d`, `wide_cap`, `wide_svg`, `wide_mob`, `legend`, `small`, `watch`, `pdf`). Order does not matter; the newest date leads the home page.
2. Put its PDF in `src/static/reports/` under the name in its `pdf` field.
3. Run `python3 build.py`.
4. Deploy the `site/` folder to Netlify (drag it onto the project's Deploys page, or ask Claude to deploy it).

## Add or change a launch

Edit `data/launches.json` (fields: `name`, `dev`, `status`, `loc`, `type`, `price`, `note`, `tag`, `img`, `acc`, `map`), put its image in `src/static/launch-img/`, update `"updated"`, then build and deploy as above. Each launch gets its own page at `/launches/<name>/`.

## Leads

All forms post to Netlify Forms:

- `report-request`: edition PDF requests and the updates list (fields: name, phone with country code, email, consent, report).
- `launch-interest`: launch detail requests (same fields plus project).

Turn on email notifications for both in Netlify: Project configuration, Notifications, Form submission notifications.

## Old links

Links to the old PDFs (`/reports/...`) redirect to their new place, via `site/_redirects`.
