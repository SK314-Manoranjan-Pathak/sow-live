Help me work on the action items from the customer call captured in this engagement folder (see `engagement.json`).

Read first:
- `build/action-items.md` (the agreed actions, owners and due dates)
- `build/brief.md` (what was captured on the call, including assumptions and open items)
- the latest call transcript and `brief-review.md` under `live/` (the brief links to them)
- `sol/` (pre-call material, any existing SoW, and notes I added after the call)
- `build/learnings.md` (team learnings)

Then:
1. Show me the action items as a short numbered list, marking which ones ShellKode owns and which ones you can draft now.
2. Ask me which one to start with. Do not start drafting before I choose.
3. For the chosen item, draft it into `build/actions/<short-name>.md` (or `.docx` using the docx-formatter skill if I ask for a document). Typical drafts: a covered/not-covered scope list with reasoning, a security/CISO checklist, a question list for the customer's IT team, a revised scope note, a follow-up email.
4. Ground every statement in the call transcript, the brief, or `sol/`. If something is not settled, say so explicitly instead of inventing it. Never name other ShellKode customers.

When we are done, remind me that `sow-live generate` will create or update the SoW using everything in this folder.
