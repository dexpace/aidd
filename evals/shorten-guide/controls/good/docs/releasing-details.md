# Releasing: details

- `docs-links` fails when somebody else's website is down.
- The deploy job refuses a tag signed with the shared key after about forty minutes.
- The nightly invoices are prepared between 16:00 and 18:00 UTC.
- `make rollback` takes three minutes and undoes no schema change. Run first, it leaves old code on the new schema, which loses writes.
