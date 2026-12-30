# Implementasi ArgoCD

## Install ArgoCD ke k8s

```bash
# buat namespace
kubectl create namespace argocd

# force install argocd
kubectl apply --server-side --force-conflicts \
  -n argocd \
  -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml

# cek pod dan events di namespace argocd
kubectl get pods -n argocd
kubectl get events -n argocd -w

# get password untuk argocd - default usernya => admin
kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath="{.data.password}" | base64 -d
```

## Tambah Ingress untuk ArgoCD

1. Override dulu konfigurasi HTTPS-nya

```bash
kubectl patch configmap argocd-cmd-params-cm -n argocd \
  --type merge \
  -p '{"data":{"server.insecure":"true"}}'
```

2. Accesible via URL https://argo.localhost

```yaml
# https://kubernetes.io/docs/concepts/services-networking/ingress/
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: argocd-ingress
  namespace: argocd
spec:
  ingressClassName: traefik
  rules:
  - host: argo.localhost
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: argocd-server
            port:
              number: 80
---
```

## Install ArgoCD CLI dan Konek ke ArgoCD

```bash
curl -sSL -o argocd-linux-amd64 https://github.com/argoproj/argo-cd/releases/latest/download/argocd-linux-amd64
sudo install -m 555 argocd-linux-amd64 /usr/local/bin/argocd

# login ke argocd
argocd login argo.localhost --plaintext --grpc-web

# listing application
argocd app list
```

## Buat Project di ArgoCD

Sebelum membuat project **ArgoCD**, pastikan:

1. Sudah membuat _manifest_ untuk deployment aplikasi
2. Tahu urutan _manifest_ yang akan dijalankan (*Gunakan `metadata.annotations.argocd.argoproj.io/sync-wave`* di YAML file)
3. Buat _Application_ resource untuk aplikasimu (ini adalah CRD (Custom Resource Deployment) dari ArgoCD sendiri)

Contoh *Application* resource ArgoCD:

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: re-learn-k8s
  namespace: argocd
spec:
  project: default
  source:
    repoURL: https://github.com/ndlrfz/Re-learn-k8s.git # repo git-nya
    targetRevision: bagian-2        # branch yang di pakai
    path: k8s                   # lokasi path manifest kubernetes
    directory:
      recurse: true             # Ubah ke false jika tidak mau baca subfolder di dalam k8s/
      exclude: '{traefik-deploy.yaml}'  # Abaikan file Helm values agar Argo CD tidak error
  destination:
    server: https://kubernetes.default.svc # target kuberbetes cluster
    namespace: bagian-1         # Ganti sesuai namespace manifest kamu
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
    syncOptions:
      - CreateNamespace=true
```

4. Apply dan monitor

```bash
kubectl apply -f argocd/application.yaml

# check detail
argocd app get re-learn-k8s
```

## Annotation ArgoCD yang Menentukan urutan Manifest yang di Jalankan

**Nomor paling kecil, yang didahulukan**.

| Wave | File / Resource | Peran |
| :--- | :--- | :--- |
| -2 | Namespace, ConfigMap, Secret | Siapkan konfigurasi & kredensial dasar |
| -1 | StatefulSet MySQL & Headless Service | Jalankan database sampai Healthy / siap menerima koneksi |
| 0 | Job migrasi (migrate.py) | Jalankan migrasi tabel setelah MySQL siap (pakai hook agar bersih tiap sync) |
| 1 | Deployment Flask API, Service, Ingress | Jalankan aplikasi & buka rute Traefik |

Annotation yang digunakan untuk menentukan urutan manifest yang akan dijalankan adalah `argocd.argoproj.io/sync-wave`:

```yaml
metadata:
  name: flask-api
  namespace: bagian-1
  annotations:
    argocd.argoproj.io/sync-wave: "1" #metadata argocd menentukan urutan
  labels:
    app: flask-api
```

