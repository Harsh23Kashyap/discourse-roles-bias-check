# UI-SPEC: discourse roles and sentence-level media bias

## Audience and job
A reader who knows NLP (the paper's first author, a reviewer, a student) and has two minutes. Job: see what the paper set out to show, how our reduced test differs, and check one real article triple sentence by sentence.

## Direction
- Product: a study page that sets one EMNLP paper's claim beside a smaller local test of it, with a viewer for real cases from that test.
- Character: exact, sober, a little archival.
- World: a news copy desk. Wire copy printed on newsprint, marked in the margin with an indelible copying pencil, whose ink is violet.
- Signature: the sentence ladder. Each article is a vertical ladder, one rung per sentence. The left notch marks a sentence the BASIL annotators labelled as informational bias; three tick columns on the right show which sentences each arm flagged (A context, B context plus roles, S shuffled roles). The three outlets that covered one event stand side by side, as the paper's triples do.
- One bright element: the ladder sheet in the case viewer. Everything else is ink on paper.

## Type pairing
Didot headings (fallback Bodoni 72, then serif), Georgia text, Menlo for figures, sentence numbers and arm codes. Weights 400 and 700 only; headings at 400. Scale: 0.875, 1, 1.25, 1.75, 2.5 rem. Body line height 1.55.

## Palette and contrast (light, dark)
- Paper #f7f4ec, raised sheet #fffdf8; ink #1f1c17; muted ink #5c564b; violet pencil #8e24a8 (accent, links, arm B ticks, focus).
- Dark: paper #1a1813, sheet #23201a, ink #ece6d8, muted #b5ad9c, violet #d7a6e8.
- Every text and line pair with its ratio is in palette.json and checked by `prt contrast`. Arm identity is carried by column position and a letter, never by colour alone.

## Spacing and layout archetype
4px base; steps 4, 8, 12, 16, 24, 32, 48, 64. Archetype: copy-desk split. The first screen puts the question and the paper's claim in a text column and one real article ladder on a raised sheet beside it, with one action. Below, five sections in reading order: the paper, our reduced test, the case viewer, checks, limits and sources. Max text width 38rem; sheets up to 72rem. Below 48rem everything stacks.

## Control states
Native select for the case, segmented radio buttons for the comparison (A against B, B against S), rung buttons for evidence, one Read through button with Pause and Reset, one Download button. Default, hover (paper step), focus (3px violet outline), pressed (darker paper), disabled (muted ink, no pointer). 44px minimum targets.

## Motion
Only the user-started Read through: the evidence cursor steps down the rungs of one article at 600 ms per sentence and stops at the last rung. It pauses on Pause, on a hidden tab and on any rung click. Under reduced motion the button is hidden and the full table is shown at once. No load animations.

## Copy tone
Plain sentences, numbers with denominators, setting named in every heading. The first screen leads with the question and the paper's result; our differing result sits in the study section as a difference in setup. Every statistic is a claim from claims.json, rendered verbatim.

## References and the decision each informed
1. Editors' copy marks on wire copy (the margin-mark convention of copy desks): the left-notch, right-tick ladder and the violet pencil accent.
2. The paper's own triple design (one event, three outlets: Fox News, The New York Times, HuffPost): three ladders side by side per case.
3. Tufte, The Visual Display of Quantitative Information (data-ink): one measured chart, an interval plot with the zero line, the tie margin and the paper's target, no gridlines beyond those.
4. Unslop signs list (Damir Sokolovsky, CC BY 4.0): no gradients, no glows, no uppercase tracked labels, one accent used for one meaning.
5. WCAG 2.2 text resize and target size: 44px controls, the stacking grids that hold at 200% and 250% text.
