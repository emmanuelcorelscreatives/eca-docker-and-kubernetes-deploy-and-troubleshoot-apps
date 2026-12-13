# 5. Rotate a Local Credential

[Course index](../../../../README.md)

## Learning objective

Change a datastore credential, restart the dependent service and verify old values are rejected.

## Current offline clarification

- [Rotation evidence worksheet](../../../../handouts/m05l05/rotation-evidence-worksheet.md) — Reuse the original lab as a reading input; distinguish setup, current-instance evidence and fresh authentication without executing rotation.

## Preserved original material

The original standalone lab is unchanged. Its live commands are not required for the offline worksheet.

- [Local PostgreSQL credential-rotation lab](resources/01-Local-PostgreSQL-credential-rotation-lab.txt) — A self-contained Compose example and the command sequence used in the lesson.

## Check your understanding

The application uses the new credential and the old one no longer works.

## Next lesson

Next, check that no credential leaked into project artifacts.
