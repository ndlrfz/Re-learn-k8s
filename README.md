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
- Menentukan jumla replikasi _pods_ untuk aplikasimu.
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

- Jika menggunakan template `podspec`, cek di bagian `resources`. Apakah system mampu menjalankan replicaSet? baik dari jumlah _CPU_ atau _RAM_.

## Deployment

- Kasta tertinggi ketika deploy aplikasi ke k8s, dan rata-rata production menggunakan ini.
- Keuntungan terbesar bisa `rollout` dan `rollback`.
- Digunakan untuk `long-running stateless application`.

files:

- nginx-configmap-deployment.yaml => configmap untuk nginx-deployment.yaml.
- nginx-deployment.yaml => contoh deployment di k8s.

```bash
k apply -f nginx-configmap-deployment.yaml
k apply -f nginx-deployment.yaml

k get deployments.apps -n nginx3
k get pods -n nginx3

# contoh rollout => ubah replica jadi 3 atau ubah image version di nginx-deployment.yaml
k apply -f nginx-deployment.yaml # re-deploy deployment
k rollout restart deployment nginx-proper-pod -n nginx3 # restart deployment
k get deployments.apps -n nginx3 # cek kembali deployment, pod akan berubah jadi 3
k get rs # menampilkan replicasets

# contoh rollback => gunakan perintah berikut
k rollout undo deployment nginx-proper-pod -n nginx3
```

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
- `stateless` => Jenis aplikasi yang tidak menyimpan session didalam pod/container, tiap request tidak tergantung dg history/riwayat sebelumnya, dan juga pod bisa di hapus/ganti kapan saja tanpa kehilakangan data krusial.
  Contoh app-nya: nginx (statuc web server), API backend, Load balancer.
  Data untuk stateless application biasanya disimpan di luar pod/container.
- `stateful` => kebalikan dari `stateless`, dia akan meyimpan data dalam pod, biasanya ada storage yang menempel pada pod. Setiap pod _stateful_ biasanya punya identitas unik. Dan juga ketika pod restart, **data harus sama**.
  Contoh app-nya adalah database (MySQL/PostgreSQL/etc), Kafka, RabbitMQ, Redis, etc.
