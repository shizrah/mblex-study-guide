# Sync study progress with Google Drive

The guide saves progress (flashcards marked "Got it", best quiz scores, missed questions, Find it and matching bests, the atlas and body map, your exam date) in each browser's localStorage. Google Drive sync copies that progress to one file, `mblex-progress.json`, in a folder you choose in your own Google Drive (your MBLEX folder), so the same progress follows you to your phone and other computers.

- **Optional.** Until the settings in `assets/js/sync-config.js` are filled in, the sync panel stays hidden and nothing loads from Google.
- **No server.** Sign-in (Google Identity Services) and Drive calls run in your browser. GitHub Pages stays a static site.
- **Narrow access.** The app asks for the `drive.file` scope only: it can see files it created and the folder you pick, nothing else in your Drive. Google lists `drive.file` as a non-sensitive scope.
- **Content stays in GitHub.** Only progress syncs.

## How it works

1. Under **Your progress**, press **Connect Google Drive** and sign in.
2. The first time, a Google folder picker opens. Choose your **MBLEX** folder. The guide creates `mblex-progress.json` there.
3. On another device, press **Connect Google Drive** again. The guide finds the file it already made (no folder picking needed), merges, and refreshes the page if anything changed.
4. While a tab is signed in (about an hour per sign-in), changes are pushed every minute and when you switch away from the tab. After that, press **Sync now**.

**Merging.** Each device remembers the copy from its last sync, so changes made on either side since then both survive, including removals (a missed question you later answered correctly, a card moved back to "still learning"). If both devices changed the same value, the higher best score wins, the faster matching time wins, and anything else keeps the device you're syncing from. The first sync on a new device combines both sides.

**Disconnect** forgets the connection on that device. Your progress stays in the browser and in the Drive file.

## One-time Google Cloud setup (about 10 minutes)

Menu names are from the Google Cloud console as of December 2026; Google renames things now and then. You need your own Google account, the one whose Drive has the MBLEX folder.

1. Go to <https://console.cloud.google.com/>, open the project picker at the top, choose **New project**, name it `MBLEx study guide`, and press **Create**. Select the new project.
2. Note the **project number**: **IAM & Admin > Settings** (or the project's **Dashboard** card) shows it as a long number.
3. Open **APIs & Services > Library**. Search for and **Enable** both **Google Drive API** and **Google Picker API**.
4. Open **Google Auth Platform** (the old **APIs & Services > OAuth consent screen** link now opens it) and press **Get started**:
   - **App information:** app name `MBLEx study guide`, user support email = your Gmail.
   - **Audience:** **External**.
   - **Contact information:** your Gmail. Agree to the policy and press **Create**.
5. In **Google Auth Platform > Audience**, leave **Publishing status** on **Testing**. Under **Test users**, press **Add users**, add your own Gmail address, and save.
6. In **Google Auth Platform > Data Access**, press **Add or remove scopes**, tick `.../auth/drive.file` (Google Drive API, "See, edit, create, and delete only the specific Google Drive files you use with this app"), press **Update**, then **Save**.
7. In **Google Auth Platform > Clients**, press **Create client**:
   - **Application type:** Web application. Name: `MBLEx site`.
   - **Authorized JavaScript origins:** add `https://shizrah.github.io` (no path, no trailing slash). For local testing also add `http://localhost:8000`.
   - Leave **Authorized redirect URIs** empty. Press **Create** and copy the **Client ID** (ends in `.apps.googleusercontent.com`). Ignore the client secret; the site never uses it.
8. In **APIs & Services > Credentials**, press **Create credentials > API key**, then edit the new key:
   - **Application restrictions:** Websites. Add `https://shizrah.github.io/*` and `https://docs.google.com/*` (the folder picker runs on docs.google.com and fails with "API developer key is invalid" without it). Add `http://localhost:8000/*` if you test locally.
   - **API restrictions:** Restrict key, tick **Google Picker API**. Save.
9. Put the three values in `assets/js/sync-config.js` (`clientId`, `apiKey`, `projectNumber`), or paste them to Claude in the project thread and it will open the pull request. These values are public by design (any page that signs in to Google shows them); the restrictions above are what protect them. Never paste the client secret.

After the change merges, the deploy workflow publishes the live site.

## Check that it works

1. **Device 1** (computer): open <https://shizrah.github.io/shizrah_dev/mblex-study-guide/>, mark a couple of flashcards "Got it" and finish a quiz. Under **Your progress**, press **Connect Google Drive**, sign in, and choose the **MBLEX** folder.
   - Expect "Progress saved to Google Drive." and the panel naming the MBLEX folder.
   - In Google Drive, the MBLEX folder now has `mblex-progress.json`.
2. **Device 2** (phone): open the same address, press **Connect Google Drive**, sign in with the same account. Expect "Loaded progress from your other devices. Refreshing…", then the same flashcard counts and best scores as device 1.
3. On device 2, finish another quiz and press **Sync now**. Back on device 1, press **Sync now**. The new score appears there too.

If Google shows "Google hasn't verified this app", that's expected while the app is in Testing: choose **Continue**. "Access blocked" usually means the account isn't on the **Test users** list or the site's address isn't an **Authorized JavaScript origin**.

## Known limits

- **Testing mode re-consent.** While the app is in Testing, Google expires your consent 7 days after you grant it, so about once a week you'll see the consent screen again when you press Sync now. Because `drive.file` is non-sensitive, you could press **Publish app** under **Audience** to stop that; Google may still ask for basic verification before showing the app name and logo.
- **Sign-in per session.** The site keeps no long-lived login. Each tab's access lasts about an hour; after that, press **Sync now**.
- **Opening the file from disk** (`dist/mblex-study-guide.html` via `file://`) can't sign in, since Google only accepts the listed origins. Use the live site or `python3 -m http.server 8000`.
- Deleting `mblex-progress.json` from Drive is safe: the next sync on any device asks for the folder again and writes a fresh file.
