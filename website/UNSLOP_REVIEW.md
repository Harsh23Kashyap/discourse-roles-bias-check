# Unslop review

Checklist: Unslop signs list by Damir Sokolovsky (CC BY 4.0, commit 620163e). Screenshots opened: qa/screenshots/desktop-home.png and qa/screenshots/phone-text-250.png from the second QA run, then the top 2,400 px of qa/screenshots/phone-text-250.png after the fourth run (3 of 3 allowed). The 200% tablet screenshot was not opened; QA's overflow and narrow-column checks passed for it.

## Signs found and fixed
- Surfaces and color, one accent for one meaning: violet marked arm B ticks, links, focus, and also the paper's target line in the chart and the left border of the evidence box. The target line and the evidence border are now ink, so violet means arm B, a link or an action.
- Layout at 250% text on a phone: the h1 at 2.5rem left about 3.5 characters per line, and the ladder rungs and the two selects pushed the page to 467 to 479 px on a 390 px viewport. Fixed with a clamped h1 size, a narrower sentence-number column, a rule column that can shrink to zero, less padding on the sheets below 30rem, and selects that shrink to their field. A third run still measured 442 px: long words in the h2 and the chart's +1.67 axis label. Headings now wrap long words and the h2 size is clamped, and the chart axis runs from -2 to +3 points so the target label stays inside. After the fourth run the top of the 250% phone page reads cleanly: the headline wraps at word or hyphen breaks, with no clipped text.
- Layout shift on desktop (Lighthouse CLS 0.137): the preview ladder grew from empty after the data loaded and pushed the status line down. The preview now has a fixed 28rem height and the main column holds at least one viewport height.

## Signs checked and not present
- No gradients, glows, blobs, glass cards or neon borders; sheets are one raised surface with a hairline.
- Headings at weight 400; no uppercase tracked labels; no italic emphasis; figures in Menlo with tabular numbers.
- No emoji, icons, badges, pills or sparkles.
- Copy: no greeting, hype words or exclamation marks; every number comes from claims.json with its denominator.
- Hero: asymmetric split, a question as the headline in the study's own nouns, one action, and a real saved case as the visual. The line above the headline is plain muted text, not a pill.
- Chart: one measured chart, two series in ink, no gridlines beyond zero, the tie band and the target.
- Motion: only the user-started read-through; no load animation, no hover scale.

## Left as is
- The arm B ticks repeat violet down every ladder. That is the one meaning the accent carries, so it stays.
- Body text uses the starter's automatic hyphenation, which splits a few long words on desktop. Not a sign on the list; noted for a later pass.
