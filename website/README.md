# Aadam Seventh: website redesign

**Nothing here has been applied to https://aadamseventh.wordpress.com/.** It awaits approval.

| Folder | What it is |
|---|---|
| `everyday-ledger/` | The full design as a WordPress block theme |
| `native-blocks/` | The same design rebuilt from WordPress's own blocks for the free Twenty Twenty-Four theme. No custom code. `additional.css` is optional and needs a paid plan |
| `art/` | Twelve original illustrations (SVG and WebP), plus the A7 mark and icon |
| `docs/` | Audit, design, test results, deployment, rollback, publishing guide |

## Which version for which plan

| | Free | Personal or higher, address kept | Personal or higher, theme uploaded |
|---|---|---|---|
| Uses | `native-blocks/` | `native-blocks/` + `additional.css` + fonts | `everyday-ledger/` |
| Homepage, topics, article page, theory list, reading paths, search | Yes | Yes | Yes |
| Newsreader and Instrument Sans type | No | Yes, by uploading the fonts | Yes |
| Dark mode, idea map, save for later, continue reading, interactive pieces, theory of the day | No | No | Yes |
| Web address | Unchanged | Unchanged | **Moves to a wpcomstaging.com address unless you own a custom domain** |

Uploading a theme switches on WordPress.com "hosting features". Their support assistant says that changes the default
address, and could not say whether old links redirect or whether followers, likes and statistics carry over. Your brief
rules out a domain change, so do not take that route until WordPress.com support has answered in writing.

It also could not confirm that template edits show to logged-out visitors on Free. Prove that on a throwaway site first.

## Status

| | |
|---|---|
| Implemented in code | Both versions, 10 article templates, illustrations, category map, draft excerpts |
| Previewed | Full design, privately, with two complete articles; the other articles link to the current site |
| Tested | See `docs/TESTING.md`. All tests ran on a local copy of WordPress, not on WordPress.com |
| Proposed, not done | Category changes, excerpts, tagline, featured images, search-engine verification, any change to the live site |
| Not built | "Then and Now". Payments and membership: nothing added or activated |
| Left out on purpose | "Most read" on the homepage: traffic is too low for the ranking to mean anything. "Start here", chosen by hand and labelled so, takes its place |
