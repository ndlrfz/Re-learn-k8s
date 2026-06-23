# Kubernetes Learning

## Namespace

- Digunakan untuk membuat group untuk sebuah resource.
- Disesuaikan dengan contoh, jenis aplikasi, ataupun kesatuan aplikasi, dll.
- TIDAK diperuntukan sebagai `security/network boundary` atau batasan, karena setiap pod beda namespace masih bisa berkomunikasi.
- Beberapa default namespace pada K8s adalah `default`, `kube-system`, `kube-node-lease`, dan `kube-public`.

```bash
# buat namespace via command
k create namespace namespace-appku

# buat namespace via yaml
k apply -f namespace.yaml

# lisiting
k get namespaces

# delete
k delete namespace namespace-appku
k delete -f namespace.yaml
```

namespace.yaml

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: namespace-appku
```

## Pod

- Unit paling kecil di k8s.
- 1 pod bisa saja mengandung 1 container atau lebih.
- Jika 1 pod lebih dari 1 container, biasanya ada tambahan sepeti `init` dan `sidecar` container.
- Container yang ada di dalam pod akan share networking dan storage.

files:

- nginx-pod.yaml => simple _pod definition_
- nginx-configmap.yaml => configMap untuk `nginx-podproper.yaml`
- nginx-podproper.yaml => _pod definisition_ yang lebih proper, based on `https://github.com/BretFisher/podspec`

```bash
k apply -f nginx-configmap.yaml
k apply -f nginx-podproper.yaml

k get pods

# 8081 => lokal laptop - 8080 => port pada pod
k port-forward nginx-proper-pod 8081:8080
```

tips:

- Pakai image dari `chainguard` untuk container yg secure by default
- Ketika deployment pods, bisa monitor pembuatan pod (semacam `tail`) dengan `k get nodes -A -w`

## ReplicaSet

- Definisikan replicaSet dari YAML file.
- `Label` adalah penghubung antara _pod_ dan _replicaSet_.

files:

- nginx-configmap-replicaset.yaml => configMap untuk ReplicaSet
- nginx-replicas.yaml => contoh konfigurasi replicaSet untuk kubernetes

```bash
k create namespace nginx2
k apply -f nginx-configmap-replicaset.yaml
k apply -f nginx-replicas.yaml

k get pods -n nginx2
k get replicasets.apps -n nginx2
```

tips:

- Jika menggunakan template `podspec`, cek di bagian `resources`, apakah system mampu menjalankan replicaSet? baik dari jumlah _CPU_ atau _RAM_.

## Kubectl Basic

```bash
k logs podname
k logs deployment/podname

k exec -it pod_name -c container_name -- bash
k debug -it pod_name -c container_name -- bash

k get pods -n nama_namespace
k get pods -A (all namespaces)
k get pods -l key=value

k port-forward pod_name local_port:pod_port
k port-forward svc/deployment_name local_port:pod_port
```

## Istilah di Kubernetes

- `taints` => semacam “tanda larangan / pembatas” pada node, biasanya terjadi ketika mau deploy Pod dan error, maka carilah `taint-nya ` atau apa yang menjadi penyebab penghalang Pod tidak bisa berjalan.
  `kubectl describe node node_name | sed -n '/Taints:/,/Unschedulable:/p'`
