# 5. Network Policies as an Extension

[Course index](../../../../README.md)

## Learning objective

Describe default-deny intent and test a narrowly scoped allow rule in the lab cluster.

## Materials

- [netpol-lab.yaml](resources/01-netpol-lab.yaml) — Create an isolated namespace with one web endpoint and two labeled diagnostic clients for repeatable policy testing.
- [default-deny-ingress.yaml](resources/02-default-deny-ingress.yaml) — Isolate incoming traffic to every Pod in the lab namespace without changing outbound traffic.
- [allow-web-from-approved-client.yaml](resources/03-allow-web-from-approved-client.yaml) — Allow only approved client Pods to connect to the web Pod over TCP port 8080.
- [network-policy-commands.txt](resources/04-network-policy-commands.txt) — Provide the complete command sequence for creating the lab, testing enforcement, inspecting the rule, and removing the temporary namespace.
- [network-policy-results.txt](resources/05-network-policy-results.txt) — Separate the intended policy configuration from the connectivity behavior actually observed in the lab cluster.

## Check your understanding

You can distinguish an intended network rule from an observed one.

## Next lesson

Next, gather proof for the working and failing connectivity paths.
