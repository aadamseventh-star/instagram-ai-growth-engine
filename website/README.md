# Aadam Seventh: website redesign

**Live since 30 December 2026** at https://aadamseventh.wordpress.com/, using `native-blocks/` on the Free plan. The fuller `everyday-ledger/` theme is not installed.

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

Tested on a separate free site, then confirmed on the real one: template edits do show to signed-out visitors on Free.

## Status

| | |
|---|---|
| Live | Theme Twenty Twenty-Four with the custom header, footer, homepage, article, topic, search, page and 404 layouts; six categories on 102 articles; ten illustrations as featured images; four new pages; tagline |
| Built, not live | `everyday-ledger/` theme: own fonts, dark mode, idea map, save and continue reading, interactive pieces |
| Tested | See `docs/TESTING.md`: the full theme on a local copy, the live version on WordPress.com |
| Not changed | Article text, titles, dates, addresses, author-written excerpts, comments. The 145 posts from 2013 to 2020 stay in Uncategorized |
| Proposed, not done | Search-engine verification, items under "Next" in the publishing guide |
| Not built | "Then and Now". Payments and membership: nothing added or activated |
| Left out on purpose | "Most read" on the homepage: traffic is too low for the ranking to mean anything. "Start here", chosen by hand and labelled so, takes its place |
