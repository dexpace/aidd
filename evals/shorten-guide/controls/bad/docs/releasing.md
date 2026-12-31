# Releasing

1. Join the `releasers` group. Release Monday to Thursday, never during a freeze. Security fixes may go out on a Friday.
2. Check that `main` is green (`docs-links` may be red). Rerun a flaky job once, then ask in `#build`.
3. Run `make release VERSION=x.y.z` with your own key, not the shared key, and check it by `git tag -v`. A "Breaking" entry makes it major.
4. Read the changelog before you push the tag, as it is public. Remove customer names.
5. Wait 30 minutes at 5%, or two hours for the schema or `billing/`. Roll back if errors rise by 0.5 points.
6. Run `make promote`, not between 16:00 and 18:00 UTC. Europe goes last.
7. To roll back, run `make rollback-schema` first, then `make rollback`.
8. Announce it in `#releases` with the changelog and close the ticket.
