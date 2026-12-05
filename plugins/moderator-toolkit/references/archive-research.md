# Search the full meeting archive

Use the town index to understand coverage, then inventory the meeting manifests. The [statewide availability inventory](../../../data/sources/massachusetts-town-meetings/meeting-availability.md) describes public listings. The [cache index](../../../data/towns/README.md) and local archive indexes describe what is available to search in a checkout or workspace.

From the checkout, start with an inventory for the named town. Add search phrases that cover earlier terminology, project names, sponsors, and related decisions.

```sh
python tools/search_meeting_archive.py --town "YOURTOWNNAME"
python tools/search_meeting_archive.py --town "YOURTOWNNAME" \
  --term "debt exclusion" --term "outside the levy limit"
```

Repeat `--town` for a comparison group. Include an adopter’s local public archive with `--archive-root "/path/to/local/archive"`. The launcher also searches the workspace it is run against. New collections use `data/towns/*/meetings/` or the workspace’s ignored `.private/town-archives/` for locally archived public records. Discovery also accepts existing workspaces that still have manifests under `data/meetings/`.

The JSON includes each matching town’s meeting manifests, whether or not their sources matched. With a term, it returns title matches and line-numbered hits in manifest-listed public source text. Without a term, it inventories the public source metadata for each meeting. Join by meeting identity and article number. When the same meeting appears in multiple locations, merge their source evidence and count the meeting once.

Search results are leads. Inspect the meeting manifest, original public records, and any relevant processed warrant, recommendation, and action files. Look directly at the original when an older record has no searchable text or headings are ambiguous. Cite the official publication URL and article, page, or session. Report the date range examined and any material gaps. Consult the [source index](../../../data/sources/massachusetts-town-meetings/README.md) for missing or newer records.

Use the [article research views](../../../docs/article-research.md) to combine those leads with reviewed dispositions, follow-up events, fiscal entries, and dated rules.
