/*
 * Google Drive progress sync settings. Fill these in to turn on "Sync with
 * Google Drive" (steps in docs/drive-sync.md). Leave them empty and the sync
 * panel stays hidden; the guide works as before, saving in this browser only.
 *
 * These values are public by design: an OAuth client ID and a browser API key
 * are visible in any web page that uses them. Restrict them in Google Cloud
 * (authorized JavaScript origin, HTTP referrer and API restrictions) instead
 * of keeping them secret. Never put a client secret here.
 */
window.MBLEX_SYNC_CONFIG = window.MBLEX_SYNC_CONFIG || {
  clientId: '',      // OAuth 2.0 Web client ID, ends in .apps.googleusercontent.com
  apiKey: '',        // API key restricted to the Google Picker API
  projectNumber: '', // Google Cloud project number (digits), used by the folder picker
};
