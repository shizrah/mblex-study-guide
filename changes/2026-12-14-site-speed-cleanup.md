### Changed
- The live site loads each diagram only when it is about to be shown (`data/diagrams/<id>.js`), instead of putting all 41 in the page. The compressed page drops from about 700 KB to about 385 KB; the single-file build still inlines everything.
- Web fonts no longer block the first paint. Metric-matched fallback fonts (resized Arial/Roboto) keep text from jumping when the web fonts arrive.
- Google's sign-in script for Drive sync loads when the sync panel comes into view, not on every visit.
- README counts and the expansion plan's status are current.
