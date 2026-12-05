# Town Meeting archive workflow

Use the [statewide source index](../data/sources/massachusetts-town-meetings/README.md) to find the town’s official publication pages and the [cache index](../data/towns/README.md) to find archived meetings. For a new town collection or a refresh, use [town-meeting-archive](../plugins/moderator-toolkit/skills/town-meeting-archive/SKILL.md). For a single meeting, use [meeting-sources](../plugins/moderator-toolkit/skills/meeting-sources/SKILL.md).

## Organize and process a meeting

Keep public meeting workspaces in `data/towns/YOURTOWNID/meetings/MEETINGSLUG/` for a repository collection or under `.private/town-archives/YOURTOWNID/meetings/MEETINGSLUG/` for a local collection. Use the date and meeting type in the meeting ID, such as `YYYY-MM-DD Annual`, with an additional identifier for multiple meetings of the same type on one date. Group continuation nights under the same meeting. See the [cache layout](statewide-meeting-cache.md) and [manifest schema](manifest-schema.md).

1. Review the meeting’s `manifest.json` against the issuing sources and record any missing or conflicting documents. Preserve the public originals and their checksums in `sources/`.
2. Extract source text under `working/extracted-text/`. Check article boundaries, document versions, vote counts, and other fields that may vary with the document layout. Keep committee recommendations, unofficial votes, clerk actions, and later decisions distinct.
3. Rebuild the draft article briefs, HTML report, and review bundle. Use the town's folder ID and display name. The optional `--meeting` argument takes the exact `meeting_id` from the manifest. Use `--package-only` to rebuild a bundle from the existing artifacts.

```sh
python tools/build_town_reports.py --town-id "YOURTOWNID" --town-name "YOURTOWNNAME" --meeting "MEETINGID"
```

Run the command from the checkout. For an external local archive, supply its town-level `meetings/` and `reports/` directories with `--meetings-root` and `--reports-root`. See the [command reference](../plugins/moderator-toolkit/references/commands.md) for the individual stages.

## Research and share the public record

Use the [full archive search](../plugins/moderator-toolkit/references/archive-research.md) when a question spans meetings or years. Verify each finding against the original public source. Use [town-meeting-history](../plugins/moderator-toolkit/skills/town-meeting-history/SKILL.md) for a shareable Markdown history. Store published-source meeting analysis in the meeting’s `research/` folder when persisting it in the archive. Keep private working papers and derived notes in ignored storage.

## Moderator sign-off

After rebuilding the artifacts, run `python tools/meeting_review.py "PATH_TO_MEETING"` to get the evidence revision. Store a local review ledger under `.private/` with the meeting ID, revision, and reviewer confirmation for each article.

```json
{
  "meeting_id": "MEETINGID",
  "source_revision": "<revision printed by the command>",
  "articles": {
    "1": {"status": "confirmed", "reviewer": "<moderator>", "reviewed_at": "YYYY-MM-DD"}
  }
}
```

To render a local overlay, run `python tools/generate_meeting_reports.py "PATH_TO_MEETING" --review-file .private/meeting-review.json --output .private/meeting-report.html`. If the source or parsed evidence changes, review affected articles again. Historical aliases can locate a migrated meeting, and its current manifest supplies the canonical ID for new ledgers.

## Private reference

Keep your authorized TMT4 copy under the workspace’s ignored `tmt4/` directory. Follow the separate [TMT4 setup guide](../data/sources/tmt4.md).
