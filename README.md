# Browser History Forensic Parser

Reads a copy of a Chrome/Edge `History` file (SQLite) and exports visits, search terms and downloads to CSV, with times in IST. It records SHA-256 before and after to check the file was not changed.

## Run
1. Put `parser.py` and a copy of `History` in one folder (close the browser before copying).
2. Run `python parser.py`.
3. Results appear in the `output` folder.

Needs Python 3. No extra packages.

## Limitations
- Does not recover deleted history.
- Search time is the last visit time of the results page.
- Reads only the main History file, not journal files.
- Use test data only; do not publish real browsing history or the History file.

## Validation
Record counts from the script matched direct SQL queries in DB Browser for SQLite: 46 visits, 9 search entries, 5 downloads (test data). Individual field values and comparison with another forensic tool are not covered.

## Note
Built as a learning project with AI assistance.
