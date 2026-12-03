# Review and retention

## Package and preview

Keep a working record per variant with a stable ID, revision, platform,
destination and account surface, voice, posting method, format, exact caption,
link/CTA, and ordered media. Include format-specific inputs such as a document
title or media alt text when part of the deliverable. Record download paths,
source references, checked rules, and open gaps. For example, a company
LinkedIn document variant might be identified as `linkedin-company / r2` and
list one PDF with the intended page sequence.

Export and inspect the actual files before seeking full approval. Check types,
sizes, dimensions, image or PDF page order, legibility, crops, and text
against the working record and the applicable rules. Name files so the
revision and order stay identifiable. Reuse a shared file only when its
contents are identical across variants. Store a SHA-256 for each final file
and keep the exact versioned caption in UTF-8 so the save or handoff can be
checked against the reviewed package.

Build one standalone HTML file per publication with tabs for the requested
platforms. Where a platform has multiple accounts or voices, make each
selectable. Show the selected destination, voice, variant ID and revision,
full copy, ordered media with slide navigation when relevant, download links,
and links to the rule evidence. Render the exported imagery or faithful views
of the exported PDF pages. Label draft substitutes, gaps, and the approximation
of native rendering. Keep feedback and approval in the conversation. Use the
attached prototype for the interaction pattern.
[BM-1043 preview decision and prototype](https://multica.bivouac.io/bivouac/issues/01a23c29-4673-7589-a12b-cc7feca9365c)

Before sharing, open the HTML, switch through every platform and account,
and check that the caption, media order, revision, status, and files follow
the selection. Check slide navigation and narrow-screen layout. Provide the
HTML and actual media files as accessible downloads. The HTML should remain
reviewable by itself.

## Approval

- Resolve approval to the exact variant and revision shown in the current
  review. Confirm scope if feedback is ambiguous. Acknowledgment of the
  preview or approval of the caption alone leaves the complete variant
  pending. When the user approves only a subset of complete variants, record
  the decision for those variants and keep the rest pending. If the user
  explicitly approves an exact, complete package with unresolved platform
  evidence, retain the editorial approval with the gap and a readiness block.
- Record approval provenance (date and conversation reference or exact
  approving statement). Preserve prior approvals that can be traced to the
  exact content they covered. Where older approval predates final exports or
  confirmed destinations, show its scope and obtain approval of the complete
  package before recording that package as approved.
- A change to copy, destination, format, media, or order requires a fresh
  revision and approval of the affected variant. Preserve the previous
  approved record and files. If revised artwork is shared, use a new file
  for the changed revision and check every variant that uses it.
- Resume a draft only from the conversation or available working files.
  If they are missing, recover confirmed content from Outline and ask for
  missing inputs needed to reconstruct the draft.

## Save to Outline

Read the [editorial rules](https://outline.bivouac.io/doc/regles-editoriales-pages-courtes-et-sous-pages-5eDSYFGoQr)
before writing. Locate the subject's existing page and update it in place,
preserving earlier approvals and unrelated edits. Create a subject page under
the appropriate marketing parent only if one does not exist. Use the connected
Outline tools and the authorized attachment workflow for downloadable files.

Store only the specifically approved variants. Include the variant ID and
revision, destination and account surface, voice, posting method, format, exact
caption, link/CTA, applicable format-specific fields, and approval provenance.
Include the ordered named media with checksums and durable file links, dated
sources, and any unresolved rule gaps. Keep unapproved
options and mixed draft previews in the working files. Before retrying,
read the subject page and match the variant ID and revision. Reuse matching
attachments and finish missing pieces without appending a duplicate record.

After saving, fetch the page and each file as a reader. Verify the variant and
revision, destination, method, format, exact text and other publishing
fields, file order, and file hashes against the approved package.
If any upload, save, or read-back check fails, keep the local approved package
and report retention as pending with the specific missing or mismatched item.
Link the Outline page once the save is verified.
[BM-1044 retention decision](https://multica.bivouac.io/bivouac/issues/01a23c29-6936-7d8a-ac98-dcc09217005d)

A future publishing workflow consumes the verified Outline variant by ID and
revision, using its destination, method, exact caption, ordered files, and
dated rules. Revisions prompted by changed rules return to conversational
approval. Content approval and retention confer no permission to post.
