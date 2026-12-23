# SQL detective case: design

**Why.** Show employers SQL, software and teaching skill in one page. First of four playable stories.

**What.** `sql-detective.html`: an invented solar shop is ₦2,000,000 short. Five clues, each with a short lesson, a live SQL editor and an evidence receipt. The reader then accuses one of six staff.

**Approach chosen.** SQLite in the reader's browser (sql.js in a worker, files hosted on this site). Rejected: a server database (cost, abuse) and a fake editor that only accepts fixed text (not real SQL).

**Rules**
- The shop, people and records are invented and the page says so. It is not a phone shop, so nobody mistakes it for the ICONIUM client.
- Any query that finds the evidence counts. Answers are checked by result, not by wording.
- Each query runs on a fresh copy, so nothing can be damaged. A query that runs over 4 seconds is stopped.
- Every clue has a hint and an answer, and a reader can open all clues at once.
- The ending says what the data does and does not prove.
- Motion: receipts print. Off when the device asks for less motion.
- Works at 360px wide and by keyboard.

**Data.** `projects/sql-case/build.py` writes `assets/data/solar-case.sql` and fails if the clues stop pointing to one person.
