# Stage 11, Lesson 63 — Build Your Own Helm Chart for the Catalog App, Line by Line

**Course:** Docker and Kubernetes: Deploy and Troubleshoot Apps (2027)  
**Instructor:** Emmanuel Corels  
**Stage:** Stage 11 — Release Strategies, Helm, Kustomize, CRDs and Operators (2027)  
**Tools verified:** Helm v4.3.3, kubectl, kind cluster `fluency`, catalog-api:3.1.0

## What You Practice in This Lesson

1. **Scaffold:** `helm create catalog` writes Chart.yaml, values.yaml, and templates. The scaffold appVersion is 1.16.0, the image repository is nginx, and the tag is empty.
2. **Chart.yaml:** `steps/01-chart/Chart.yaml` sets appVersion to 3.1.0. The chart version stays 0.1.0.
3. **values.yaml:** `steps/02-values/values.yaml` sets the repository to catalog-api, the tag to 3.1.0, and service targetPort to 8080.
4. **Ports:** `steps/03-ports` points containerPort and the Service targetPort at service targetPort, because catalog-api listens on 8080.
5. **Install:** `helm install` creates revision 1. The response is version 3.0.0, because the template does not set APP_VERSION and the process reports its built-in default.
6. **Upgrade:** `steps/final/templates/deployment.yaml` sets APP_VERSION from the chart appVersion. `helm upgrade` creates revision 2, and the response becomes version 3.1.0.
7. **Package:** `helm package ./catalog` saves `catalog-0.1.0.tgz`. `helm show chart` reports appVersion 3.1.0 and chart version 0.1.0.

## Setup

```bash
export KUBECONFIG=/tmp/l31-kubeconfig
cd stage-11/lesson-63
kubectl apply -f namespace.yaml
```

## Commands and explanations

See [COMMANDS_AND_EXPLANATIONS.md](../../COMMANDS_AND_EXPLANATIONS.md) and the [Lesson 63 cheat sheet](Lesson_63_Cheat_Sheet.pdf).
