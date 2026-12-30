# CI/CD GitHub Actions dan ArgoCD

Alur pipeline:

```
push ke bagian-3
  └─ GitHub Actions (CI)
       1. Checkout code
       2. Login ke DockerHub
       3. Buildx + build & push image → ndlrfz/book-app:latest dan :<git-sha>
       4. Clone repo GitOps
       5. sed: ganti baris `image:` di k8s/api-deployment.yaml ke tag = git sha
       6. Commit & push ke repo GitOps
             └─ ArgoCD (CD)
                  ├─ detect repo GitOps berubah
                  └─ sync otomatis ke cluster (prune + selfHeal)
                       └─ Kubernetes pull image dari DockerHub → rollout Deployment
```

