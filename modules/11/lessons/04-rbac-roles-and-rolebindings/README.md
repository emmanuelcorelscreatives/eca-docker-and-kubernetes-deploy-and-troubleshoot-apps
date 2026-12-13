# 4. RBAC Roles and RoleBindings

[Course index](../../../../README.md)

## Learning objective

Create a minimal diagnostic Role and RoleBinding and test allowed and denied actions.

## Materials

- [diagnostic-rbac.yaml](resources/01-diagnostic-rbac.yaml) — Apply a dedicated diagnostic identity with permission to list Pods in one existing application namespace.
- [Diagnostic authorization checks](resources/02-Diagnostic-authorization-checks.txt) — Check the intended Pod-list permission and specific actions that were not granted.

## Check your understanding

Your diagnostic identity can perform its intended action but not the tested extra action.

## Next lesson

Next, review where namespace and policy boundaries help.
