# Review package and retention

## Build the HTML

Write a UTF-8 JSON package and run the bundled standard-library Python renderer:

```bash
python3 scripts/build_review.py /absolute/path/publication.json /absolute/path/review.html
```

Resolve the script relative to this skill's directory. Follow the environment's
command wrapper rules. Media paths resolve relative to the JSON file. The result
embeds the media and needs no server, framework, account connection or database.

The package has this shape (values below are illustrative, not approved content):

```json
{
  "title": "Publication subject",
  "publication_id": "subject-slug",
  "variants": [
    {
      "id": "instagram-company",
      "platform": "instagram",
      "voice": "Company",
      "account": "Company account, destination to confirm",
      "version": "v1",
      "status": "Draft, awaiting review",
      "format": "Selected format, verified separately",
      "caption": "Exact proposed caption",
      "note": "What changed or remains unverified",
      "media": [
        {
          "path": "slide-01.png",
          "alt": "Meaningful visual description",
          "ratio": "4/5"
        }
      ]
    }
  ],
  "sources": [
    {
      "rule": "Applicable rule",
      "url": "https://official-source.example/rule",
      "checked_at": "Actual retrieval date",
      "applies_to": "Platform, account surface, format, method",
      "result": "Verified or explicit unresolved gap",
      "effective_at": "Documented effective date, if stated",
      "consequence": "How this post complies, or what remains to check"
    }
  ]
}
```

Platforms are `facebook`, `instagram`, `linkedin` and `x`. Include only selected
platforms. Give each platform/voice pair its own variant ID. Text-only variants
may have an empty media list. JPEG, PNG, WebP and GIF images are embedded as data
URLs. HTML media are displayed in a sandboxed frame with scripts disabled: use
one self-contained static slide per file, with inline styles/fonts/images and no
toolbar. HTML is a mockup, not an exported production image. PDFs remain separate
deliverables; show their pages through image/HTML previews, not as fake images.

The template's character counter is raw Unicode code points. It does not certify
platform-specific counting or link behavior. Check those separately. Avoid
embedding an old preview with stale approval/account/status labels as slide art.

Inspect the final review on desktop and mobile. Verify every variant's full
caption, media sequence, CTA, account and revision; check tab/voice switches,
slide controls and expand/copy behavior. Label native UI simulation as approximate.

## Approval record

Approval names the variant, destination/voice and exact revision. Retain the
approved caption and ordered files, not only “approved” or a mutable preview URL.
Capture the actual user confirmation and date. Approval of a layout or workflow
alone does not approve the post contents. If scope is unclear, ask before marking
content approved. Unknown account details may remain on a draft, not on a claim
that the package is ready for that destination.

Changes create a new revision of the affected variant. Preserve the prior approved
package until its replacement is explicitly approved. Editing a shared media file
affects every approved variant that uses it; retain an immutable copy or use a
new filename rather than overwriting the approved file. Partial approval leaves
the other variants pending. No approval in this workflow sends a post.

## Save approved content in Outline

Use one page per subject, reusing an existing page where present. Read current
content and editorial rules before writing, and patch only the relevant section.
Retain:

- The exact approved caption for each platform/account/voice/revision.
- Ordered media attachments, their filenames and format. Reference shared assets
  explicitly so variants cannot silently pick up a different revision.
- The reviewed HTML package and the source-rule records it used.
- Approval date and its conversation or issue reference when available; otherwise
  a faithful summary of the actual confirmation, without fabricating a URL.
- Any outstanding exports or source-verification gaps, clearly distinguished
  from completed files. Keep delivery tracking in Multica when applicable.

Do not attach unrelated unapproved variants as though the whole package were
validated. Build a review package containing only the approved variants for the
approved record; retain the broader draft separately in the conversation/files.
Do not promote other drafts to Outline without a user request.

Read back the saved page and verify its text, attachment association and links.
If saving or uploading fails, preserve the local package and report exactly what
remains unsaved. On resumption, recover drafts from the conversation/files and
approved versions from their Outline subject page; do not infer missing approval.
