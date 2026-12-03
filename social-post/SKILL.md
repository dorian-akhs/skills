---
name: social-post
description: Create and adapt social posts with text, visuals, a multi-platform HTML preview, conversational approval and Outline retention. Use for preparing or revising Facebook, Instagram, LinkedIn and X posts, including Timelab content.
---

# Social post

Prepare one subject with platform-specific variants. Review text and media together
in one standalone HTML file. Revisions and approval happen in the conversation.
This skill prepares content; account connection, sending and scheduling belong to
a separately authorized publishing workflow.

## Establish the publication

Reuse decisions already made in the conversation. Establish the subject, audience,
objective, language, platforms, company/personal voice and intended account before
claiming a variant is ready. Ask only for missing decisions that affect the work;
continue independent preparation while waiting. Mark an unknown account clearly
in drafts rather than inventing a handle or borrowing another account's rights.

For Timelab, read [references/timelab.md](references/timelab.md) for existing content,
visual references and product-claim checks. For other subjects, use their supplied
sources and branding. Keep prior approvals intact when adapting existing content.

The result of this step is a clear scope and a list of source material to reuse,
with unresolved account or content decisions visible.

## Check current platform rules

Before each new publication or material revision, read
[references/platform-rules.md](references/platform-rules.md) and verify the rules
for each selected platform, format, account surface and intended publication
method using current official documentation. A stored limit is evidence to
revalidate, never a timeless constant. Keep technical constraints distinct from
editorial recommendations.

Record the rules actually used, source URLs, retrieval dates, applicability and
unresolved gaps alongside the draft. If a source is unavailable, continue
unaffected drafting and label the affected format unverified. Do not silently
substitute advertising rules or native-app limits for API restrictions.

Completion requires dated evidence or an explicit gap for every applicable rule
used to claim compatibility. Do not promise that limits remain current forever.

## Create the variants

Write and design for the selected platforms and voices. A personal post needs its
own perspective; do not merely replace a company name with “I.” Avoid inventing
personal experiences, product capabilities, customer results or testimonials.

Produce text and visuals, including carousels when useful. Reuse approved assets
and visual direction. Use available image/design tools when new visuals are
needed. Video production is outside the initial flow unless separately requested.

Match each variant's link/CTA, caption, ordered media and delivery format to the
verified rules. A multi-photo post and a document post are different formats even
when they reuse slides. Label HTML mockups, pending exports and completed PNG/PDF
files accurately. Verify the exported files before marking them ready.

Give every variant an ID and revision. Identify existing approvals versus new
proposals. If a change affects approved text, media, ordering, account or format,
create a new revision and request approval of the changed package.

## Show one review file

Read [references/review-and-retention.md](references/review-and-retention.md) for
the package shape and the approval record. Use `assets/review-template.html` and
`scripts/build_review.py` to build the same review structure as the validated
prototype: platform tabs, voice selection, text/media together, slide navigation,
full caption and version/status. The template is presentation, not a platform
validator or an approval database.

Make the file self-contained. Inspect it at desktop and mobile widths and check
platform/voice switching, media order, captions, CTA and version labels. Check
applicable text limits using the platform's actual counting convention; label a
raw character count as raw. Do not invent engagement numbers, account identities
or active publishing controls. State that native layouts and text truncation are
approximated.

When T3 `html_preview` and `html_render` are available, preview then render the
HTML inline. Pass inline HTML if local paths are rejected. Otherwise provide the
standalone file through the available artifact mechanism. Always retain a usable
file link; a screenshot alone cannot replace the interactive review.

Completion requires a working review file showing the scoped variants, their
current revisions and any unresolved limitations. Ask for feedback in the chat.

## Revise, approve and retain

Apply feedback to the identified variants and show the revised package. Treat
approval of the review interface separately from approval of post contents.
Record explicit approval against the exact platform, account/voice, revision,
text and ordered media. Ask if a casual “OK” has an ambiguous scope. Approval of
some variants leaves the others pending.

Keep drafts in the conversation and working files. On explicit content approval,
save the approved variants and attachments to one Outline page per subject,
following the reference's retention checks and the workspace's editorial rules.
An unavailable Outline connection does not erase the working package: report the
save as pending and retain its files. Never report a draft as saved or published.

Finish by linking the review file and any saved Outline page, naming the approved
and pending variants and missing exports. No publication is performed by this
skill. A future publishing workflow must recheck rules when preparation is no
longer current and seek renewed approval if the approved package must change.
