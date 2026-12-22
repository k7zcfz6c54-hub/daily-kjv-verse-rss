# Daily KJV Verse RSS

This project publishes a daily RSS feed containing the YouVersion Verse of the Day reference and the complete King James Version (KJV) passage text. It retains the latest 30 entries.

## One-time setup

1. Register an app at https://platform.youversion.com and obtain its App Key.
2. In the YouVersion Platform portal, accept the KJV Bible license/terms for that app. The app must be authorized to access KJV text.
3. In this repository, open **Settings → Secrets and variables → Actions → New repository secret**. Name it `YVP_APP_KEY` and paste the App Key as its value. Never commit the key.
4. Open **Settings → Pages** and choose **GitHub Actions** as the build and deployment source.
5. In **Actions**, run **Build daily KJV RSS** once with **Run workflow**.

After the first successful workflow run, the feed URL will be:

https://k7zcfz6c54-hub.github.io/daily-kjv-verse-rss/feed.xml

The workflow runs daily at 13:15 UTC (07:15 Central Standard Time). The feed is public. Confirm that the applicable YouVersion API and Bible license terms permit the intended public RSS distribution before publishing.

## Local run

```bash
python -m pip install requests
YVP_APP_KEY=your_key python generate_feed.py
```
