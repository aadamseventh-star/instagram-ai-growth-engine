# Tests

## Live site, 30 December 2026, signed out
- 15 kinds of page at 390px and 1440px: all load with the new layout, header, footer and subscribe box. Comment forms are present on articles. RSS and sitemap load. The phone menu opens.
- All 247 posts compared with the copy taken before the change: text, links, images, titles, dates, addresses and tags are the same. The endings of 109 automatic excerpts differ, because the theme writes "[…]" in place of "Continue reading".
- Lighthouse (lab; some WordPress.com scripts were blocked, which flatters it):

| Page | Phone: performance / LCP | Desktop: performance / LCP | Accessibility | SEO |
|---|---|---|---|---|
| Home | 100 / 1.4s | 100 / 0.5s | 100 | 100 |
| Article (used cars) | 92 / **3.1s** | 99 / 0.8s | 97 | 100 |

- axe: no findings in the design. Remaining findings come from colours typed inside articles and from WordPress.com's own cookie notice, comment loader and comment-like link.
- Known: of the 60 newest posts, 487, 484, 482 and 475 scroll sideways by 28 to 68px at 390px, from fixed-width chart labels typed into the articles.
- The heading font could not load in the test browser, so screenshots here show a substitute serif.
- Not measured yet: real-visitor speed after the change. Not tested: sending a comment or a subscription.

# Before launch: local copy

These are **lab results on a local copy** (WordPress 6.7, trimmed). The live service runs 7.2 and adds its own scripts, so expect lower scores there.

## Lighthouse: full theme
| Page | Phone: performance / LCP | Desktop: performance / LCP | Accessibility | Best practice | SEO |
|---|---|---|---|---|---|
| Home | 99 / 1.8s | 100 / 0.4s | 100 | 96 | 100 |
| Article (used cars) | 99 / 1.9s | 100 / 0.5s | 100 | 96 | 100 |
| Kerala topic | 100 / 1.7s | 100 / 0.4s | 100 | 96 | 100 |
| Theory library | 100 / 1.4s | 100 / 0.4s | 100 | 96 | 100 |
| Longest article (46 minutes) | 94 / **2.7s** | 100 / 0.6s | 100 | 96 | **92** |

CLS was 0.012 or lower. INP needs real visitors and was not measured. Misses: the longest article is over the 2.5s target and under the SEO target, because of vague link text inside the article.

## Before, for comparison
- **Real visitors, last 28 days (WordPress.com):** LCP 2.96s (needs improvement), INP 40ms (good), CLS 0 (good).
- **Lighthouse on the live homepage:** phone 95 / 2.5s, accessibility 89; desktop 100 / 0.6s, accessibility 93. Some WordPress.com scripts and fonts were blocked in the test environment, which flatters these scores and can distort the "before" screenshots.

So speed is not the main gain. Structure, readability and accessibility are.

## Other checks
- axe (WCAG 2.2 A and AA rules): no findings on 123 pages at 390px, or on key pages at 1440px in light and dark. An automated scan finds only some barriers; no screen-reader or user testing was done.
- No sideways scrolling on key pages at 320, 360, 390, 412, 768, 1024, 1366, 1440 and 1920px.
- 16 interactions passed: search, dark mode memory, save and continue reading, text size, idea map, sliders and others.
- 10 article templates: blocks recognised, no axe findings. Not opened in the WordPress.com editor.
- Native version: no axe findings on 6 page types with its CSS. Without it, one tested article scrolls sideways by 38px on phones and has 16 low-contrast lines, both from colours and widths typed into the article.
