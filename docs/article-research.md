# Article research and moderator review

The [article decision record skill](../plugins/moderator-toolkit/skills/article-decision-record/SKILL.md) combines the manifest, parsed warrant, motions, committee recommendations, and local action records. Rebuilding a meeting writes `working/article-decisions.json`. Report bundles include it under `review-data/` when available. The command can also generate the record directly from existing artifacts.

## Research views

Run these commands from the checkout. Replace `PATH_TO_MEETING` with the dated workspace and `PATH_TO_TOWN_MEETINGS` with the town’s directory of meeting workspaces. Omit `--output` to write to standard output. Use `--article` to narrow the Markdown views.

```sh
python tools/article_research.py decisions "PATH_TO_MEETING" --article 3 --output .private/article-3.md
python tools/article_research.py follow-up "PATH_TO_TOWN_MEETINGS" --output .private/follow-up.md
python tools/article_research.py fiscal "PATH_TO_TOWN_MEETINGS" --output .private/fiscal-history.md
python tools/article_research.py rules "PATH_TO_TOWN_MEETINGS" --as-of YYYY-MM-DD --output .private/rules-history.md
```

Before reviewing an upcoming session, save a baseline. After refreshing the source manifest and parser outputs, compare the new record to that baseline.

```sh
python tools/article_research.py record "PATH_TO_MEETING" --output .private/prep-baseline.json
python tools/article_research.py changes "PATH_TO_MEETING" --baseline .private/prep-baseline.json --output .private/prep-changes.md
```

The change report compares proposals, motion text, committee recommendations, source checksums when available, withdrawals recorded by a reviewer, and dependencies that name another article. An item absent from the new output needs verification before it is described as withdrawn.

## Record verified evidence

Save a JSON object with an `entries` array at `research/article-evidence.json` in the meeting workspace. Each entry requires `article`, `kind`, `source_id` from the manifest, `pinpoint`, and `summary`. Use only independently published official evidence. Include `source_sha256` when recorded in the manifest to recheck annotations after the source is replaced. Use `event_date` for the date of the recorded action.

| Kind | Additional fields |
| --- | --- |
| `disposition` | `status` and, where established, `motion_label` and `vote` |
| `follow_up` | `event_type`, `status`; optional `event_date` for a decision, ballot result, or other later action |
| `fiscal` | `fiscal_year`, `series`, `category`, and decimal `amount`; use the same series name only for like-for-like observations. Supported categories are operating appropriation, capital appropriation, borrowing authorization, transfer, rescission, and actual expenditure. |
| `rule` | `provision` and, when established by the source, ISO dates `effective_from` and `effective_through` (exclusive). An approval or adoption date alone leaves the effective period unresolved. |
| `dependency`, `withdrawal` | The verified condition or withdrawal in `summary`; include `related_article` for a dependency when known. |

Parsed entries are leads. The reports distinguish reviewed facts, missing facts, and parsed dispositions that need review. Committee positions and published unofficial vote reports remain separate from clerk dispositions. Unmatched Attorney General and ballot files appear in the follow-up review queue.

## Natick examples

- [2009 referral](../data/towns/natick/meetings/2009-10-20-annual/research/article-evidence.json), Article 11.
- [2024 zoning action and Attorney General decision](../data/towns/natick/meetings/2024-04-23-annual/research/article-evidence.json), Article 21.
- [2025 amended budget](../data/towns/natick/meetings/2025-04-22-annual/research/article-evidence.json), Article 3, Motion A.
