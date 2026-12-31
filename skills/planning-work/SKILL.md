---
name: planning-work
description: "Use when scoping or designing a change that closes several issues or builds a whole feature, in one pull request or several (a tracking issue, a milestone, a brief): cutting it into slices or pull requests, writing a design or brief that another session builds from, building parts in parallel and joining them, deciding where an issue found during that work goes, or updating a tracking issue's state."
---

# Planning large changes

A change that closes several issues or builds a feature lands either as one pull request, built in
slices when large, or as several pull requests at once. Each pull request stays one logical change,
and a large one is reviewed slice by slice. The rules are in `references/large-changes.md`, in the
order of the sections below. The repository's own `CLAUDE.md`, `AGENTS.md` and skills come first.

## What the repository supplies

- Its specification or design documents, which a design reads and amends where it changes a
  behaviour they state. Without them, its docs and the issues' own text.
- Where it tracks work. Without a tracker, the plan is a file the person names. Where `gh issue` is
  refused, as in a cloud session, take `aidd:shipping-prs/references/github-rest.md`.

## Any change that closes several issues

- **Before designing**, measure the family the issues belong to
  (`references/large-changes.md#measure-the-family-first`), read every consumer against every
  mechanism (`references/large-changes.md#sweep-consumers-before-recommending`), and follow what
  the tracker has decided
  (`aidd:shipping-prs/references/commits-and-prs.md#follow-recorded-decisions`).
- **The design** is written when its change is next, against a recorded base
  (`references/large-changes.md#design-against-its-base`), with every decision made in it
  (`references/large-changes.md#decisions-made-before-the-build`), each order or choice admitting
  one result (`references/large-changes.md#order-or-choice-admits-one-result`), and the tracker
  searched again before the build
  (`references/large-changes.md#re-search-the-tracker-before-the-build`). It names each normative
  requirement its change touches, with the amendment for each one whose behaviour it changes.
- **Handing work on** points at the design and caps every count
  (`references/large-changes.md#hand-off-points-at-the-design`); a changed decision changes every
  record of it (`references/large-changes.md#changed-decision-updates-every-record`).
- **What the work finds** goes to its mechanism's owner with a number
  (`references/large-changes.md#found-issue-goes-to-its-mechanism`); a deferred finding is recorded
  by symbol (`references/large-changes.md#deferred-finding-by-symbol`). One found while a pull
  request is in review joins it only where the fix changes that pull request's own mechanism.
- **A tracking issue** keeps its state in its body
  (`references/large-changes.md#tracking-issue-state-in-its-body`), and each lesson it records goes
  to the skills by `aidd:curating-skills` before its state is updated.

## A change built in slices or in parallel parts

- Each slice is reviewed as it lands, the foundation first
  (`references/large-changes.md#review-each-slice-as-it-lands`).
- Parallel parts settle in the design what they share, and the join diffs it
  (`references/large-changes.md#parts-settle-what-they-share`), keeping one version where the
  repository stamps one (`references/large-changes.md#one-version-at-the-join`).

## Several pull requests at once

- Each field, option and file two of them touch has one owner
  (`references/large-changes.md#one-owner-per-shared-fact`).
- Those touching one fact are reviewed on their trial merge, or become one
  (`references/large-changes.md#review-together-what-touches-one-fact`).
- No version is assigned ahead of the merge
  (`references/large-changes.md#no-version-ahead-of-the-merge`).
- Another contributor's pull request on a shared fact is recorded, and left its author's
  (`references/large-changes.md#another-contributors-pull-request`).

## References

- `references/large-changes.md`: scoping, designing, handing on, slicing and joining a change that
  closes several issues, and running several pull requests at once.
