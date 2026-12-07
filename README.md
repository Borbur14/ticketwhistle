# borbur-videos (borbur.net)
Every video under https://borbur.net/videos/ (98 files, 7 Dec 2026), so borbur.net deploy sessions copy them from GitHub
instead of re-downloading them from borbur.net before each deploy (that cost ~2.8 GB of Netlify bandwidth a day,
~56 Netlify credits/day). Branch is separate from TicketWhistle's `main`; clone it alone:

    git clone --depth 1 -b borbur-videos https://github.com/Borbur14/ticketwhistle /home/claude/borbur-videos
    cp -rn /home/claude/borbur-videos/videos/. <site>/videos/

New or changed videos: copy them into videos/ here, commit and push (see push_videos.sh).
