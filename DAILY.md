# Daily Short
Each step must succeed before the next. If one fails, stop and report; never upload twice for one date.
1. `DATE` = today in Europe/Paris (YYYY-MM-DD). If `episodes/DATE.json` is already on main, check the channel's newest uploads before doing anything.
2. `bash setup.sh`
3. Write `episodes/DATE.json`, same fields as `episodes/first.json`. Three NEW English riddles (easy, medium, tricky): traditional or your own, not copied from a book or site, family friendly, one clear correct answer. Read the older episodes first; no repeats. Re-solve each riddle and check the answer. Vary hook, title and theme (animals, food, numbers, wordplay, season). `style` = day of the year. `say` (optional) = spoken form of a question with numbers. `art` = a Noto emoji name that shows the answer.
4. `python3 check.py episodes/DATE.json` must print OK.
5. `python3 make.py episodes/DATE.json stills`, look at `sheet.png`: nothing cut off, right pictures.
6. `python3 make.py episodes/DATE.json full videos/DATE.mp4`
7. `bash publish.sh DATE` prints the public link.
8. Zapier: inspect_zapier_actions for YouTube (`YouTubeV4CLIAPI`, `upload_video`), then upload to channel Froty Producer (UCm6nwn35da6n8YA_Uik8dzQ): title, description and tags from the episode, video = the link, privacy_status public, made_for_kids false.
9. On error 429, check that nothing was uploaded, wait 10 minutes and retry once. Then stop.
