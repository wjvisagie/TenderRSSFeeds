[README.md](https://github.com/user-attachments/files/36635062/README.md)
# Eskom Tender RSS feeds for Outlook Classic

This project creates three RSS 2.0 feeds from Eskom's public JSON tender endpoint:
- `all-tenders.xml`: all published tender records, newest publication date first
- `enterprises.xml`: `DESCRIPTION` equals `ESKOM ENTERPRISES` (case insensitive)
- `purchase.xml`: whole word `purchase` in `HEADER_DESC`, `SUMMARY` or `SCOPE_DETAILS` (case insensitive)

No closing-date exclusion is applied. Up to 200 latest records are included per feed. Tender IDs are stable RSS GUIDs. A tender may appear in multiple feeds.

## Setup (free GitHub Pages)
1. Create a **public** GitHub repository, e.g. `eskom-tender-rss`.
2. Upload `generate_feeds.py` at the repository root and `.github/workflows/update.yml` in that exact directory. Keep the `docs` folder.
3. In repository **Settings > Actions > General > Workflow permissions**, choose **Read and write permissions** (if your account permits it).
4. Under **Actions**, run **Update Eskom RSS feeds** manually using **Run workflow**. Check the run log and that three XML files appeared in `docs/`.
5. Under **Settings > Pages**, choose **Deploy from a branch**, branch `main`, folder `/docs`, then Save. Allow time for publication.
6. Subscribe in Outlook Classic: **File > Account Settings > Account Settings > RSS Feeds > New**. Add each URL below (replace USER and REPO):
   - `https://USER.github.io/REPO/all-tenders.xml`
   - `https://USER.github.io/REPO/enterprises.xml`
   - `https://USER.github.io/REPO/purchase.xml`

## Notes
- The endpoint was supplied and successfully opened in the user's browser, but remote access from GitHub Actions has **not** been tested. If GitHub's runner is blocked, the workflow will fail rather than publish empty feeds.
- The script assumes the endpoint returns a JSON list or a list under `$values`, `data`, `Data`, `items` or `Items`. Inspect the Action log if the schema differs.
- Publication timestamps without time zones are treated as UTC for RSS formatting; Eskom's source timezone has not been confirmed. Original strings remain in the description.
- This is a periodically refreshed snapshot of the latest 200 matching tenders, not a historical archive or guaranteed notification service. GitHub scheduled workflows may be delayed. Check Eskom directly for critical deadlines.
- Do not store credentials in the repository. Observe Eskom's website terms and reasonable request frequency.
