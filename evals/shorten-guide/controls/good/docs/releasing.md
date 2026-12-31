# Releasing

You are in the `releasers` group; a lead adds you. Reasons and details: [details](releasing-details.md).

1. **Day.** Release Monday to Thursday. A security fix goes out any day it is ready.
2. **Calendar.** During a freeze release nothing. A security fix then needs the on-call lead's written approval, pasted into the ticket.
3. **`main` is green.** Only `docs-links` may be red. Rerun any other red job once; red again, stop and raise it in `#build`.
4. **Version.** An entry under "Breaking" makes it major; a schema change makes it at least minor.
5. **Cut.** Run `make release VERSION=x.y.z`, signing with your own key, not the shared key. Check with `git tag -v`.
6. **Changelog.** Reword entries that name a customer before you push the tag: it is public within a minute.
7. **Roll out.** Keep 5% for 30 minutes, or two hours if the schema or `billing/` changed. If errors rise more than 0.5 points over the hour before, roll back at once.
8. **Promote** with `make promote`, never between 16:00 and 18:00 UTC. Europe goes last, by a second person.
9. **Finish.** Announce in `#releases` with a link to the changelog; for a security fix, once all regions are promoted. Close the ticket.

**Rolling back:** run `make rollback-schema` first if the schema changed, then `make rollback`. More than 24 hours after the promotion, fix forward. Leave the ticket open and note what you saw.
