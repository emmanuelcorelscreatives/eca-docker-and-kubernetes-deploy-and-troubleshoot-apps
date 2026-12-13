# M05L03 — Secret shape, not a resource to apply

Input for the [configuration exercise](config-and-secret-lab.md). The narrated
`app-secret.example.yaml` is reproduced here as a reading example, not an
apply-ready file:

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: app-credentials
type: Opaque
stringData:
  DATABASE_PASSWORD: REPLACE_LOCALLY_DO_NOT_APPLY
```

The placeholder is not a password. Do not substitute a real value into this
handout or commit, print, or share a populated manifest. `stringData` is the
text input form. The API represents submitted contents under `data`; base64 is
encoding, not encryption. A full Secret YAML/JSON dump, even with encoded values,
is not a safe inspection artifact. In the narrated exercise a metadata listing
and key name/byte count suffice; a byte count does not establish that a credential
works. Creation alone does not inject anything into a Pod.

Catalog uses **a different name, key and namespace**: `postgres-auth`,
`POSTGRES_PASSWORD`, `app-lab`. Follow the Catalog dependency recipe rather
than deploying this shape or renaming a populated Secret.
