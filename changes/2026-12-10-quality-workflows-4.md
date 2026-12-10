### Fixed
- Site health check: the live page is smoke-tested with the smoke test from the commit it was built from, so a site a few commits behind isn't reported as broken for features it doesn't have yet.
- Source link check: moved-URL reports no longer show the default `:443` port.
