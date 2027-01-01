# Stage 9 Finale Challenge: Diagnose Service, DNS, Gateway, TLS and NetworkPolicy Failures

Use the Cilium policy cluster with KUBECONFIG=/tmp/l47-kubeconfig. Work in the lesson lab directory. Apply one fault at a time, record the symptom, diagnose the object that is wrong, restore the original manifest, and confirm the baseline before the next fault. Do not recreate the cluster to make an error disappear.

Baseline checks before you start:

1. From the policy node, request https://catalog.example.com/ through the Gateway proxy address 10.96.109.213, with the lab CA and --resolve. Confirm HTTP 200.
2. From the untrusted Pod, run nslookup for catalog-api.routing-lab.svc.cluster.local. Confirm it resolves to 10.96.87.213.
3. From the untrusted Pod, wget the catalog Pod address on port 8080. Confirm that direct Pod access times out. That timeout is the expected policy result, not a new fault.

Then diagnose these five faults:

1. Apply faults/01-service-selector.yaml. Send the HTTPS request three times and record each status. Explain why one response can still be 200. Use kubectl describe svc, kubectl get endpoints, and kubectl get endpointslice. Compare the Service selector with the catalog Pod labels. Restore catalog-service.yaml and confirm the EndpointSlice lists both catalog Pod addresses and HTTPS returns 200.
2. Apply faults/02-dns-policy.yaml. Run nslookup from untrusted, then request HTTPS by address from the policy node. Explain why DNS fails while HTTPS by address still works. Check that CoreDNS is Running and labeled k8s-app=kube-dns, and describe allow-dns. Restore allow-dns.yaml and confirm the name resolves again.
3. Apply faults/03-gateway-route.yaml. Record the HTTPS status. Read the HTTPRoute parentRefs and the route status conditions. Compare sectionName with the Gateway listener names. Restore catalog-routing-https.yaml and confirm Accepted=True and HTTPS 200.
4. Apply faults/04-tls-secret.yaml. Record the curl result and run openssl s_client against 10.96.109.213:443 with servername catalog.example.com. Read the HTTPS listener conditions, then kubectl get certificate,secret,certificaterequest. Explain why a Ready Certificate does not prove the listener can use it. Restore catalog-gateway-https.yaml and confirm the listener is Programmed and HTTPS returns 200.
5. Apply faults/05-networkpolicy.yaml. Record the HTTPS result and the port 80 redirect. Describe allow-gateway and compare its namespace selector with kubectl get namespace envoy-gateway-system --show-labels. Check the proxy Pod labels and the Envoy log response flags. Confirm untrusted is still blocked from the catalog Pod. Restore allow-gateway.yaml and confirm HTTPS 200 while untrusted remains blocked.

See solution/ only after attempting the challenge.
