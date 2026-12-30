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

## Service

- Service adalah seperti load balancer di tengah ReplicaSet
- Menggunakan _pod label_ untuk menentukan pod mana yang akan menerima trafik
- Ada 3 macam services di k8s:
  1. **ClusterIP**: Pakai IP internal k8s environment
  2. **NodePort**: Pakai IP host, tetapi pada port tertentu (_diantara port 30000 to 32767_)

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

## Pod

- 1 pod bisa saja berisi lebih dari 1 `container`
- Biasanya, 1 pod berisi 1 `container app`. Tetapi ada juga `container sidecar`, contoh untuk monitoring app-nya
- Jika beberapa container dalam 1 pod, maka ia `shared namespace` - punya network interface yang sama dan tidak boleh berjalan di port yang sama
- Keuntungan 1 pod untuk 1 container adalah agar lebihmudah untuk scaling
- Ada istilah `init container` - simplenya adalah `startup service` dalam linkup pod.
- `init container` di definisikan dibawah `spec` pada YAML file

Beberapa perintah `kubectl` untuk manajemen pod:

```bash
k get pods
k describe pod namapod
k get pod namapod -o wide

k port-forward namapod port

k logs namapod
k logs namapod --timestamps=true
k logs namapod --since=2m
k logs namapod --tail=10

# jika pod ada 2 container
k logs namapod -c container1
k logs namapod -c container2
k logs namapod --all-containers

k cp namapod:/path/file.txt /tmp/file.txt
k cp /tmp/file.txt namapod:/path/file.txt

k exec namapod -- perintah
k exec namapod -- ps -aux

k exec namapod - bash
```

## Pod dan Container Lifecycle

Gimana sih **pod** dan _container_ itu hidup dan berjalan di k8s?

Berikut **phase atau siklus pod** di Kubernetes:

1. **Pending**: artinya _container_ belum berjalan. Initial phase dari pod,
2. **Running**: setidaknya satu _container_ sudah berjalan
3. **Succeed**: biasanya sebagai penanda untuk _pod_ yang berjalan hanya **1x** saja, tidak terus menerus. Artinya adalah _container_ sudah berjalan dan _gracefully terminated_
4. **Failed**: artinya 1 atau lebih _container_ dalam pod tidak berjalan - _terminated unsuccessfully_
5. **Unknown**: terjadi jika service **kubelet** tidak reporting ke API server. Biasanya terjadi karena jaringan _worker node_ terputus

Berikut adalah **kondisi pod** di k8s:

1. **PodScheduled**: indikasi apakah pod sudah di schedul-kan oleh controller untuk berjalan pada worker node
2. **Initialized**: indikasi pahwa _init container_ sudah berjalan dan sukses
3. **ContainersReady**: indikasi bahwa semua _container_ didalam _pod_ sudah berjalan
4. **Ready**: pod sudah berjalan dan siap untuk menerima trafik dari client

```bash
kubectl describe pod namapod
kubectl get pod namapod

kubectl get pod namapod -o json | jq .status.phase
kubectl get pod namapod -o json | jq .status.conditions
```

Berikut adalah **state/status container** yang harus diperhatikan:

1. **Waiting**: kondisi saat _container_ menunggu untuk dijalankan. Cek field `reason` dan `message` untuk mengetahui kenapa container dalam kondisi waiting
2. **Running**: _container_ sudah berhasil dibuat dan sebuah proses didalamnya berjalan. Lihat pada bagian `startedAt` (indikasi waktu container berjalan)
3. **Terminated**: indikasi bahwa _proses_ yang dijalankan di _container_ _terminated/dimatikan_. Cari dibagian `startedAt` dan `finishedAt` untuk mengetahui waktu container berjalan dan di matikan. Pastikan juga cek bagian `exitCode` untuk indikasi kenapa proses dalam container _terminated atau dimatikan_
4. **Unknown**: indikasi status _container_ tidak diketahui

```bash
kubectl get pod namapod -o json | jq .status.containerStatuses
```

## Pod dan Container Healthy

Konsep penting **container auto-restart** di k8s:

> Ketika controller membuat schedule untuk _pod_ agar berjalan pada _node_ tertentu, maka _kubelet_ akan menjalankan _pod_ tersebut.

> Jika _proses_ yang ada didalam _container **mati**, maka _kubelet_ akan melakukan _restart_ container tersebut secara otomatis. Dan juga ketika aplikasi error dan menyebabkan _container_ **crash**, maka kubernetes akan secara otomatis melakukan restart pada container tersebut.

> Artinya, secara otomatis kubernetes akan me-**restart** setiap container yang mati secara otoamtis tanpa campur tangan DevOps.

```bash
# -w untuk mode watch
kubectl get pod -w
kubectl get events -w
```

## Pod Restart Policy

Di atas kita sudah tahu bahwa kubernetes akan _merestart_ pod/container yang crash secara otomatis. Disisi lain, kubernetes juga menyediakan _restart policy_ untuk pod/container yang bisa kita definisikan pada **podSpec**.

Berikut _pod restart policy_ pada k8s:

1. **Always**: default restart policy di kubernetes dan akan merestart setiap _pod atau container_ yg crash/berhenti
2. **OnFailure**: pod akan restart otomatis jika pod tersebut mati karena error/failure/crash (non-zero exit code)
3. **Never**: pod tidak akan pernah direstart, walapun gagal running

Kubernetes punya mekanisme tersendiri untuk handle automatic restart pod atau container, yaitu **Exponential back-off**. Berikut kronologi/phase-nya:

1. Saat pod terminated untuk pertama kali, maka kubernetes akan melakukan _restart_ untuk pod tersebut **immediately**
2. Jika setelah di restart kok error lagi, maka ada jeda **10 detik**, baru _restart_ lagi
3. Jika _error/terminated_ lagi, maka jeda jadi **20 detik**, baru _restart_ lagi
4. Jika masih _error/terminated_ lagi, maka jeda jadi **40 detik**, baru akan _restart_ lagi
5. Jika masih _error/terminated_ lagi, maka jeda akan tambah **2x lipat**, sampai maksimal jeda **5 menit** (_worst-case-nya_)
6. Timing _exponential back-off_ akan ke-**reset** jika pod berjalan dan tidak error/crash selama **10 menit**

```bash
# di bagian state, cari reasonya - contoh "CrashLoopBackOff"
# di bagian message, muncul timer berapa lama kita harus nunggu (jika CrashLoopBackOff)
kubectl get pod namapod -o json | jq .status.containerStatuses
```

## Istilah di Kubernetes

- `taints` => semacam “tanda larangan / pembatas” pada node, biasanya terjadi ketika mau deploy Pod dan error, maka carilah `taint-nya ` atau apa yang menjadi penyebab penghalang Pod tidak bisa berjalan.
  `kubectl describe node node_name | sed -n '/Taints:/,/Unschedulable:/p'`
- `stateless` => Jenis aplikasi yang tidak menyimpan session didalam pod/container, tiap request tidak tergantung dg history/riwayat sebelumnya, dan juga pod bisa di hapus/ganti kapan saja tanpa kehilakangan data krusial.
  Contoh app-nya: nginx (statuc web server), API backend, Load balancer.
  Data untuk stateless application biasanya disimpan di luar pod/container.
- `stateful` => kebalikan dari `stateless`, dia akan meyimpan data dalam pod, biasanya ada storage yang menempel pada pod. Setiap pod _stateful_ biasanya punya identitas unik. Dan juga ketika pod restart, **data harus sama**.
  Contoh app-nya adalah database (MySQL/PostgreSQL/etc), Kafka, RabbitMQ, Redis, etc.
