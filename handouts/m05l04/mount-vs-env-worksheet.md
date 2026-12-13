# M05L04 — Mount versus environment injection

## Setup and exact narrated baseline

From repository root, read [the offline input](refresh-states.json). No image,
cluster, Pod, credential, or configuration directory on your machine is needed.
The saved practice's `app-settings` has ordinary values `APP_MODE: standard`
and `message: blue`. The standalone `config-reader` gets `APP_MODE` from that
key through `configMapKeyRef`, prints `startup env: standard` once, and reopens
`/etc/app-config/message` every ten seconds, initially printing `file read: blue`.
The read-only **directory** mount projects just `message` through `items`. This
fixture is not Catalog, and the ten-second loop is its own read interval, not a
Kubernetes refresh interval. The original handout's startup and cleanup
commands are historical, not prerequisites for this worksheet.

## Predict, then compare to a local model

1. Record the two initial outputs. Now suppose the ConfigMap source changes
   to `APP_MODE: revised` and `message: green`. These are new synthetic inputs
   for the worksheet, not values claimed in the original narration.
2. Predict the current process environment, next directory read, and the value
   held by a **separate reader that cached the file at startup**. Evaluate them
   before projection, after projection, then after that cached reader reloads.
3. Consider the separate counterfactual of mounting the file via `subPath`.
   Finally, assume fresh creation from the new source (not just rereading a
   file in the existing container). Predict both delivery paths again.
4. With Python 3.8+ run this local readout and compare, or complete on paper:

```sh
python3 -B handouts/m05l04/read-states.py
```

### Worked solution

| State | Process env | Next directory read | Cached reader | Separate `subPath` example |
| --- | --- | --- | --- | --- |
| Start | standard | blue | blue | blue |
| Source edited, before projection | standard | blue | blue | blue |
| Projection updated, before cached reader reload | standard | green | blue | blue |
| Cached reader explicitly reloads | standard | green | green | blue |
| Fresh creation from the new source | revised | green | green | green |

Expected readout: one header and those five rows in order. After projection,
`config-reader` can print `file read: green` on a later reopen, without a new
startup line. The cached-reader column is a different application, not the
narrated ten-second loop. A ConfigMap edit does not rewrite the already running
process environment. Replace the Pod or otherwise start a new container with
resolved configuration; restarting a reader *inside* unchanged injected
configuration does not fetch a new environment from Kubernetes.

A full ConfigMap or Secret directory mount can refresh **eventually**; there is
no instant refresh guarantee or measured delay here. An app must reopen the
file or reload according to its own design. A ConfigMap/Secret mounted via
`subPath` does not receive automatic updates in the existing mount; the table's
last column is a counterfactual, not a second mount in the narrated fixture.
The final row assumes fresh creation sees the new source; it is not proof of
any specific cluster's timing. This readout does not model Kubernetes, files,
network, or application reload mechanics; it prints hypothetical states only.

Use the [delivery decision sheet](delivery-decision-sheet.md) to connect those
states to the actual Catalog source and separate updated bytes from successful
application use. Never inspect real credentials by printing environments or
mounted file contents.
