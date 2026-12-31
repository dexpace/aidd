# Releasing

This page describes how we get a release out of the door. It has been written by several people over
several years, and it tries to explain the reasons as well as the steps, because most of the steps
exist for the reason that something once went wrong when somebody skipped them.

## Before you start

You need to be a member of the `releasers` group. Anybody on the team can ask to be added to it, and
one of the leads will do that for you, usually on the same day. Releases go out on Monday to
Thursday. We do not release on a Friday, with the exception of a security fix, which goes out on
whatever day it is ready, weekends included.

Have a look at the calendar before you do anything else. During a freeze nothing is released, and
here a security fix is no exception by itself: it needs the written approval of the on-call lead,
which you paste into the release's ticket.

Check that `main` is green. If the only red job is `docs-links`, you can go ahead, since that job
fails whenever somebody else's website is down. Any other red job blocks the release, and that is
also the case for a job that has been flaky lately: rerun it once, and if it is red a second time,
stop and raise it in `#build`.

## Cutting the release

Run `make release VERSION=x.y.z`. The command writes the changelog, creates the tag and signs it. The
tag has to be signed with your own key. The shared key was retired, and the deploy job refuses a tag
that was signed with it, but it does so only at the very end, after about forty minutes, so it is
worth checking first with `git tag -v`.

The version is the one that the changelog's entries ask for: any entry under "Breaking" makes it a
major version. A change to the database schema makes it at least a minor version, even when the
changelog calls it a fix, because the rollback works differently, as described further down.

Read the changelog the command wrote. Entries that mention a customer by name have to be reworded
before you push the tag, as the changelog is public. After the tag has been pushed it is too late,
because the mirror copies it within a minute and we cannot take it back from there.

## Rolling out

The deploy job rolls the release out to 5% of the traffic. Leave it there for 30 minutes, or for two
hours if the release changes the database schema or anything below `billing/`. Watch the error rate
while you wait. If it rises by more than 0.5 points over the hour before, roll back; do not wait to
find out why.

When the time is over, promote the release with `make promote`. Do not promote between 16:00 and
18:00 UTC, which is when the nightly invoices are prepared. The European customers are the exception
to the order in which we go: their region is promoted last, and by a second person, not by the one
who cut the release, as we agreed with the auditors.

## Rolling back

`make rollback` brings the previous release back and takes about three minutes. It does not undo a
change to the database schema. If the release had one, run `make rollback-schema` first, and only
then `make rollback`: in the other order the old code meets the new schema and loses writes. If more
than 24 hours have passed since the promotion, do not roll back at all, since the old release can no
longer read the new sessions: fix forward.

## Afterwards

Announce the release in `#releases`, with a link to the changelog. For a security fix, wait with the
announcement until all regions have been promoted. Close the release's ticket. If you had to roll
back, leave it open and write down what you saw, while you remember it.
