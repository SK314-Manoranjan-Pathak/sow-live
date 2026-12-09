# sow-live: pilot onboarding guide

## What this is

**sow-live** is a tool that runs on your Mac during a customer discovery call and handles the brief-gathering work in the background, so a Statement of Work can be generated as soon as the call ends — without anyone going back to the customer with questions afterwards.

It listens to the call, transcribes it locally, and shows you a floating panel with:
- the **questions still needed** to write a properly scoped SoW, updated as the conversation moves
- **answers to customer questions** looked up in AWS documentation in real time (regional availability, model choices, pricing)
- **flags** when something said on the call conflicts with a known gotcha (data residency, on-prem connectivity, boundary confusion)

When the call ends, you get a filled brief, an evidence file showing every field with the transcript quote behind it, and a draft follow-up email. You then choose whether to generate the SoW immediately, work on the agreed action items, or add more context first.

**What it does not do:** it does not join the meeting as a bot. It runs on your laptop, reads the audio that is already playing through your Mac, and processes speech locally (Whisper). No audio is uploaded. Only the transcript text goes to the AI model.

---

## Before your first call

### 1. Install

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh   # skip if you already have uv
uv tool install git+https://github.com/SK314-Manoranjan-Pathak/sow-live
sow-live init
```

`init` checks and installs everything needed: Whisper, ffmpeg, draw.io, LibreOffice, Kiro CLI. It also downloads the speech model (~550 MB) and compiles the overlay window. Run it again if something fails.

### 2. Grant two macOS permissions

Go to **System Settings > Privacy & Security** and enable both of these for your terminal app (Terminal, iTerm2 or Warp):
- **Microphone**
- **Screen & System Audio Recording**

Restart your terminal after granting them.

### 3. Test your setup

```bash
sow-live check
```

You should see `✓` next to everything. Play a YouTube video and speak during the test so both audio streams are measured.

### 4. Sign in to the ShellKode wiki (once)

```bash
sow-live wiki-login
```

This opens a browser for a Google sign-in. The wiki is used for two things: team learnings specific to what is being discussed on the call, and answers to "have you done this before?" questions. Without this, a generic fallback is used.

---

## Standard workflow

### Step 1 — Create the engagement folder (~5 minutes before the call)

Each customer project gets its own folder under `~/Desktop/SoW`. **Never mix two customers in the same folder**, because the agents read everything in `sol/` when writing the SoW.

```bash
sow-live new "Acme Bank" "Credit decisioning POC"
```

After creating it, the tool asks:
```
Existing material for this project (path to file or folder; Enter to skip):
```

Paste or drag in an existing SoW, notes, emails, or a project folder. The file is copied into the engagement's `sol/` folder. You can add several paths, one at a time. Press Enter to skip and type context manually later.

If you already have files, use `--from`:
```bash
sow-live new "Acme Bank" "Credit decisioning POC" --from ~/Documents/Acme
```

Your `~/Desktop/SoW` folder will now contain:
```
acme-bank-credit-decisioning-poc/
  sol/           ← put everything about this project here
  build/         ← the brief, SoW and other generated files go here
  live/          ← each call session lives here
  .kiro/         ← IDE hooks and MCP settings for this engagement
```

### Step 2 — Start the call assist

Run this about **5 minutes before the call starts**:

```bash
sow-live start --client "Acme Bank" --minutes 60
```

The tool asks a few setup questions:
1. **Headphone check:** if audio is playing through your Mac speakers, it warns you. Switch to headphones before continuing — otherwise your mic picks up the customer's voice and both sides appear as yours.
2. **Context:** if `sol/` has readable files, it uses them. Otherwise it asks you to paste or drag in a path, or type a brief description.
3. **Call type:** press Enter for auto-detect, or choose:
   - `d` — first discovery call
   - `r` — refining an existing SoW (put the existing SoW in `sol/` first)
   - `t` — technical deep-dive
4. **Who is on the call:** e.g. `Priya (ShellKode), Rahul (ShellKode), Anil (Acme, analytics), Meera (AWS)`. This helps the tool separate your team's proposals from customer requirements. Press Enter to skip.

The floating overlay window opens, and after about a minute the first questions appear.

### Step 3 — During the call

A translucent window floats in the top-right corner of your screen. It is **hidden from screen sharing**, so the customer never sees it even if you share your whole screen.

**The questions list** shows what to ask next, ordered by what will help the SoW most. The subtitle under each question says what it unblocks. Questions follow the conversation — they won't jump to an unrelated topic while someone is mid-explanation.

**Commands** are typed in the box at the bottom of the overlay or in the terminal:

| Command | What it does |
|---|---|
| `a 2` | Mark question 2 as asked (it shows ⏳ while waiting for the answer) |
| `x 2` | Mark question 2 as answered (use this if the transcript missed it) |
| `d 2` | Dismiss question 2 — it won't come back |
| `p 2` | Pin question 2 to the top |
| `n <text>` | Add a note; the agent treats it as a confirmed fact |
| `? <question>` | Look up something in AWS documentation |
| `w <question>` | Search the ShellKode wiki (past experience, learnings) |
| `n vocab: Perfios, Karza` | Add domain terms to help the speech recognition |
| `go` | Start the call clock if it hasn't started yet |
| `r` | Refresh the questions now |
| `o` | Reopen the overlay window if it closed |
| `end` | Finish the call |
| `quit` | Stop without finalising (resume later with `sow-live finalize`) |

**Examples:**

```
n 100-150 LAP applications per month, capped in the POC
n CISO review is mandatory before go-live
? is Bedrock Guardrails Classic tier available in ap-south-1
w have we done a credit underwriting POC for an NBFC before
```

**The answers panel** shows responses from AWS documentation (tagged `[aws]`) and from the ShellKode wiki (tagged `[wiki]`). Wiki answers describe past work without naming other customers. Hover over an answer or type `e 1` to expand it. `🔒` lines are for your eyes only and are never shown to the customer.

**A note on headphones:** if the echo warning appears (`🎧 your mic is picking up the call audio`), the transcript contains duplicates. Put on headphones to fix it. The agent filters most echoes automatically, but it is not perfect.

### Step 4 — Ending the call

Type `end` in the overlay or terminal. The tool:

1. Runs a final pass to produce the definitive brief (about a minute).
2. Writes everything before asking you anything, so Ctrl-C cannot lose the brief.
3. Asks for the Service Agreement details (legal name, address, dates). Press Enter to skip any field — they stay as placeholders.
4. Shows a menu:

```
What next?
  1) Generate the SoW from this call
  2) Work on the action items agreed on the call
  3) Add more context about the call first
  4) Edit the Service Agreement details
  5) Save and exit
```

The recommended option is marked. If you choose 2, Kiro opens in the engagement folder and walks you through drafting the action items (covered/not-covered list, CISO checklist, follow-up email, etc.).

If you pick 5, come back later with:
```bash
sow-live finalize "Acme Bank"
```

### What you get after the call

Inside `~/Desktop/SoW/<engagement>/`:

| File | What it is |
|---|---|
| `build/brief.md` | The SoW brief: every field with status and evidence quote |
| `build/action-items.md` | Actions agreed on the call, with owners |
| `live/<session>/brief-review.md` | Each field with the exact transcript line behind it |
| `live/<session>/followup-email.md` | Draft recap email to the customer |
| `live/<session>/transcript.md` | Full transcript |

**Review `brief-review.md` before generating the SoW.** Speech recognition sometimes mishears numbers, company names and Indian fintech terms. Every field shows the quote it came from, so wrong extractions are easy to spot and fix in `brief.md`.

---

## Generating the SoW

After reviewing the brief:
```bash
sow-live generate "Acme Bank"
```

This opens Kiro CLI in the engagement folder. Because the brief is marked as live-captured, the SoW pipeline skips the clarifying round and goes straight to generating the document. The output is a branded `.docx` and a PDF preview in `build/`.

If you have an existing SoW in `sol/`, the pipeline produces an updated version that keeps agreed content and applies what changed on the call.

---

## Subsequent calls with the same customer

Run `sow-live start` again with the same client name:
```bash
sow-live start --client "Acme Bank" --minutes 45
```

The tool finds the existing engagement and starts from the previous call's state. Fields already captured come in as `previous_call` entries, open questions carry forward, and AWS answers from earlier calls that are under 30 days old show instantly without a new lookup.

---

## Useful commands

**List all engagements:**
```bash
sow-live list
```
```
Folder                                   Engagement                  Calls  Last call   Status
acme-bank-credit-decisioning-poc         Acme Bank: Credit...        2      27/11/2026  brief ready
abc-retail-voice-assistant-poc           Abc Retail: Voice assis...  1      30/11/2026  brief ready
finserve-capital-support-assistant       FinServe Capital: ...        2      26/11/2026  SoW generated 26 Nov
```

**Open an engagement in Kiro IDE** (to work on the SoW by hand):
```bash
sow-live open "Acme Bank"
```

**Refresh the wiki learnings digest** for an engagement (after signing in to the wiki):
```bash
sow-live learnings "Acme Bank"
```

**Bring in an old framework project folder:**
```bash
sow-live import ~/Downloads/old-project-folder --client "Client Name" --project "Project"
```

**Show where everything is stored:**
```bash
sow-live paths
```

**Upgrade:**
```bash
uv tool upgrade sow-live
```

---

## Troubleshooting

**Overlay window closed mid-call:** type `o` in the terminal to reopen it. The terminal panel works throughout.

**"No signal" for Remote (call audio) in `sow-live check`:** grant **Screen & System Audio Recording** to your terminal app in System Settings and restart the terminal.

**Questions feel generic or off-topic:** add notes with `n` to steer the agent. For a refinement call on an existing SoW, use `--call-type refinement` and put the existing SoW in `sol/`.

**A field is wrong in the brief:** open `build/brief.md` in any editor and correct it before generating the SoW. The evidence file at `live/<session>/brief-review.md` shows the original source quote.

**Speech recognition mishears a company or product name:** add it mid-call with `n vocab: Perfios, Karza`. For recurring terms, add them to `~/.sow-live/config.toml` under the `asr.vocabulary` key.

**Kiro headless call fails:** run `sow-live check`. The error usually says which model is unavailable. Update the model in `~/.sow-live/config.toml`:
```toml
[models]
live = "claude-sonnet-5.5"
advisor = "claude-sonnet-5.5"
org = "claude-sonnet-5.5"
final = "claude-opus-5.5"
```

**Re-run the final pass on a finished session:**
```bash
sow-live finalize "Acme Bank" --rerun
```

**Something went wrong during setup:** `sow-live init` is safe to run again and fixes what is missing.

---

## Privacy and data

- Audio is captured locally and processed by Whisper, which runs on your Mac. No audio leaves your machine.
- Transcript text is sent to Kiro's AI models (backed by Amazon Bedrock) over an encrypted connection for the question updates and the final pass.
- Engagement folders, transcripts and the knowledge graph are stored on your Mac only under `~/Desktop/SoW` and `~/.sow-live`. Nothing is uploaded to a shared location.
- The overlay window is excluded from screen sharing and screenshots at the macOS level.
- The ShellKode wiki MCP is read-only during calls. The tool never creates or edits wiki pages without an explicit `sow-live wiki-seed` command.
