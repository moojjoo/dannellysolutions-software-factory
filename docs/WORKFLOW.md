# Solo-developer delivery workflow

## Plan: `/feature <description>`

Inspect the application repository, identify existing related issues, create an issue with scope, acceptance criteria, security/privacy, tests, and cost impact. Assign to `moojjoo`; add to the appropriate GitHub Project when supported. Do not modify source until `/execute`.

## Implement: `/execute <issue>`

1. Read `AGENTS.md`, current architecture, existing workflows, and issue requirements.
2. Create `feature/<issue>-<slug>` from the latest `main`.
3. Make focused changes and add tests. Never commit secrets. Use Conventional Commits with the repository issue identifier as the scope: `<type>(<prefix>-<issue>): <subject>` (for example, `docs(DS-18): document PR title policy`). The type remains one of the repository's supported Conventional Commit types, the issue number is not zero-padded, and the subject remains imperative.
4. Open a **non-draft** PR linked to the issue. Title it `<prefix>-<issue>: <summary>`, using the application contract's `pr_title_prefix` and the linked repository issue number (for example, `DS-16: Document pull request titles`). Do not pad issue numbers. Keep `Refs #<issue>` or the approved final-completion marker in the PR body; the title is not a replacement for issue linking. No mandatory Copilot reviewer for a solo-developer account.
5. Run all required build, unit, Playwright, CodeQL, and secret checks. Repair failures on the branch; never bypass a red check.
6. Enable GitHub auto-merge where supported; the GitHub platform merges only when required checks and branch rules pass. If not supported, leave the PR open and report the blocker.
7. After merge, verify the app's existing `main` workflow deployed **Dev**, and record its immutable commit SHA. Never claim deployment merely because a PR exists.

## Promote: `/execute prod` (and optional `/execute test`)

Dev and Prod are mandatory; Test is optional and exists only when the application contract lists `test` in `environments`. `/execute test` applies only to those applications.

Promote the **same immutable commit SHA** verified in Dev. Explicit owner commands authorize each environment separately. Use protected GitHub Environments, artifact digest verification, and workflow permissions. Production must use the SHA and artifact digest that passed the last lower environment: Test when declared, otherwise Dev acceptance. Never rebuild from an unverified moving branch. Failed deployment must not advance the release pointer.

## Exceptions

Security-sensitive changes, destructive database migrations, IAM expansions, or unexpected costs require separate review. A factory template is not a substitute for a real application's verified deployment process.
