# Making an HTML paper

Make one standalone HTML file when a paper is ready to share. Keep the existing Hugo abstract and PDF pages. Use the [reader template](reader.html) for the full text. Both files in this folder are working references outside the published site.

## For each paper

1. **Match the draft.** Start with a private copy of the latest working LaTeX, the figures, the bibliography and any supplement. Open the matching PDFs. Check the date, authors, acknowledgments and presentation venues. An earlier arXiv upload can look identical in the body and still have the wrong title page.
2. **Convert the text.** In the copy, put the main paper, appendices and supplement in reading order. Keep one title and one document, remove the supplement's duplicate cover and retain its numbering and references. Compile normally to resolve citations. For a combined source named `main.tex`, run `make4ht -u -f html5 main.tex mathml` from that folder. If conversion fails, simplify the preamble in the copy. For Gatekeeping, this meant removing PDF tagging and adapting custom cross-references and pseudocode.
3. **Assemble the reader.** Copy [reader.html](reader.html). Replace the sample material with the converted body, keeping the MathML and unique IDs. Bring in figure captions and notes, endnotes and both bibliographies. Make cross-references within the paper and supplement point to local `#id` targets. For offline use, put the images in data URLs and replace the font link with embedded Alegreya font faces.
4. **Check it against the PDFs.** Compare headings, equation numbers, accents and superscripts, algorithm steps, figure notes and references. Test a citation, a note and its return link, a proof, and links in both directions between paper and supplement. Try a phone width and a desktop width. Only wide formulas should need sideways scrolling.
5. **Add the reader.** Save the finished file at `static/research/<slug>/html/index.html`, matching the folder in `content/research/<slug>/index.md`. The [paper links partial](../layouts/_partials/paper_links.html) checks for this file and puts `[html]` last, after `[supplementary material]` when present. It opens in the same tab. No front matter change is needed. Start `hugo server` and check the link on both the research list and the abstract page before the usual manual deployment. Leave generated `docs/` files alone.

The Gatekeeping preview used XeLaTeX and BibTeX for the reference copy and TeX4ht for HTML and MathML. The converter produced an intermediate page. The reader template supplies the layout, navigation and figure controls. Check the converted math separately even when every link works.

## Keep the design consistent

- Follow the site's [paper page](../layouts/research/single.html). Use a white background, Alegreya, dark text and dark green links. Put the title, author names, full draft date and `[SSRN] [pdf]` above the abstract. Use the SSRN URL and the PDF filename from the paper's front matter. The PDF lives at `/research/<slug>/<filename>` on the site. Omit unavailable links. Skip the banner and arXiv link.
- Keep the reading column at most 735 px wide. Use one column on phones. Keep acknowledgments expandable and the supplement on the same page. Preserve published numbering.
- Copy the bookmark rows into both Contents lists. Show sections initially. A section title jumps to it. Its arrow expands just its subsections. Use a plain link when a section has no children. Keep the desktop sidebar collapsible and phone Contents closed until tapped.
- For a revision, replace the same file, keep existing IDs where possible and repeat the PDF checks.
