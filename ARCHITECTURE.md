# CCxC Backend Foundation — architecture notes

## The simple picture
- PostgreSQL is the durable filing cabinet.
- Django is the application engine and business-rule layer.
- Django Admin is the first internal control room.
- Django REST Framework is the API foundation for future interfaces.

## Data models in this first slice
- Market: country/market reference.
- Entity: canonical identity for a person, organisation, space, project, production, sector, system or funding programme.
- Relationship: typed connection between two entities.
- Source: evidence/source record.
- EntitySource: connects an entity to a source.
- Claim: a factual assertion with an explicit review status.
- AuditEvent: administrative event record (the model is present; automatic event capture is a next implementation step).

## Identity and trust
An Entity has a UUID primary key. A human-readable record code is a label, not the permanent identity. Visibility (who may see it) and verification (how well-supported it is) are separate concepts. New claims start unverified.

## Current limitations — do not deploy publicly yet
This is the first runnable foundation, not the complete CCxC platform. Typed profile tables, editorial workflow, contributor and institutional management, granular object-level permissions, automatic audit capture, public-field allow-lists, media/object storage, robust export/restore automation and production hardening remain planned build steps.
