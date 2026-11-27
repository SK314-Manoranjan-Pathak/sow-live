Generate the SoW using the sow-generator skill (v2 orchestration) for the engagement in the current folder, starting from a **live-captured brief**.

`build/brief.md` was written by sow-live during the customer call and is marked `<!-- source: sow-live -->`. The clarifying round already happened with the customer on the call, so:

1. Skip Step 0's overview request, skip PASS 1 (gap analysis), and skip Step 2 (the clarifying round). Do not ask me questions.
2. Read `build/brief.md`, the call transcript and the evidence file it links to, `build/action-items.md` if present, `build/learnings.md` (team learnings), and everything in `sol/`, including notes added after the call and any drafts in `build/actions/`.
3. **If `sol/` contains an existing SoW or proposal for this engagement, treat it as the baseline.** Produce an updated SoW that keeps its structure and agreed content, applies what changed on the call (additions, removals, clarified boundaries, new assumptions), and resolves conflicts in favour of what was agreed most recently. In your final report, list the changes against the baseline section by section.
4. Anything still `{{placeholder}}`, marked _inferred_, or listed under open items: state it as an explicit assumption in the SoW (sections 10 Assumptions and 11 Out of Scope). Never invent values. Never name other ShellKode customers. Attribute requirements only to the customer, not to ShellKode or AWS suggestions that the customer did not accept.
5. Run PASS 2 (populate) respecting the dependency DAG, then assemble, generate the `.docx`, validate, and render the PDF preview, exactly as in the skill.
6. At the end, list for me: the output file path, the assumptions you made because of gaps, the changes against the baseline SoW (if any), and any cross-section inconsistencies you found.
