# Step-by-step Deploy Flask API ke K8S

## 1 - Buat Namespace

Namespace = isolasi environment untuk deployment aplikasi

```bash
k apply -f k8s/namespace.yaml
```

## 2 - Buat ConfigMaps dan Secrets

- configMaps = untuk env yang sifatnya umum dan **bukan kredensial**
- secrets = untuk env yang sifatnya secret, hanya untuk **kredensial**

Cara pemakaianya ada 2:

1. via `env` untuk ambil spesifik configMaps atau secrets

Alurnya ini: `env => name => valueFrom => configMapKeyRef atau secretKeyRef => name dan key`

```yaml
env:
  - name: MYSQL_ROOT_PASSWORD
    valueFrom:
      secretKeyRef:
        name: api-secret
        key: DB_PASSWORD
  - name: MYSQL_DATABASE
    valueFrom:
      secretKeyRef:
        name: api-secret
        key: DB_NAME
```

2. via `envFrom` untuk ambil semua configMaps atau secrets sekaligus

Alurnya ini: `envFrom => configMapRef atau secretRef => name configMaps atau secrets-mu`

```yaml
envFrom:
  - configMapRef:
      name: api-config
  - secretRef:
      name: api-secret
```

## 3 - Buat Service dan Statefulset untuk MySQL

* Service = dia yang expose aplikasimu, nah disni adalah `mysql`
* Statefulset = aplikasi yang butuh data persistent

Spesifikasi `mysql` yang dibuat:

1. Type service `ClusterIP: None`, artinya `mysql` adalah _headless_ service, tidak memiliki **ClusterIP** dan tidak melakukan load balancing via **kube-proxy**. Pod yang lain akan bisa _secara langsung_ konek ke `mysql`, tanpa perantara. Biasanya digunakan untuk tipe _Stateful workloads_ seperti database.
2. Konfigurasi `mysql` statefuleset:

    - Setup `MYSQL_ROOT_PASSWORD` dan `MYSQL_DATABASE` via `env`
    - Setup mount untuk `mysql` *data directory* via `volumeClaimTemplates`

## 4 - Buat Job untuk Migration

Job adalah `pod` yang hanya menjalankan tugas/command/task kemudian mati. Contoh disini, cocok untuk `migration` command.

Untuk migrasi database API, 

1. `Job` disini hanya akan menjalakan perintah `python3 migrate.py` yang sudah ada dibungkus di Docker image.
2. `Job` juga akan mengakses `configMaps` dan `Secret` via `envFrom`

## 5 - Buat API Service dan deployment

1. Service - dia yang akan expose Flask API-nya. Jika pakai Ingress seperti `trafik`, maka di service gunakan `type: ClusterIP`
2. Deployment = yang menjalankan workload aplikasimu adalah **Deployment**. Biasanya buat menjalankan aplikasi yang _stateless_, tidak butuh _persistent_ data. Dalam deployment, biasanya ada `Pod` dan `ReplicaSet` (berapa jumlah replika aplikasi yang mau dijalankan)
3. Setiap pod, kita bisa setting maksimal resource dan limit, baik dari `memory` dan `CPU`
4. Gunakan **Probes** untuk mendeteksi apakah system sudah ready, error, atau perlu restart?
    * startupProbe = "Sudah selesai belum persiapanya?" - sesuaikan lama aplikasi bisa bener-bener UP, biar tidak di restart oleh `livenessProbe`.
    * readinessProbe = "Apakah sudah siap untuk melayani pembeli?" - 
    * livenessProbe = "Apakah kamu sehat, atau perlu restart?" 
    * Rumus dasar Probe di k8s adalah `Batas Waktu Toleransi = initialDelaySeconds + (periodSeconds x failureThreshold`

## 6 - Install Traefik Ingress via Helm

1. Tambahkan traefik repository ke Helm

```bash
helm repo add traefik https://traefik.github.io/charts
```

2. Update Helm repository

```bash
helm repo update
```

3. Buat **DaemonSet** untuk Traefik - Helm sifatnya akan meng-override default value dari chart traefik 
4. Sebuah DaemonSet hanya akan jalan 1 pod, di node yang telah di tentukan. Contoh disini adalah melalui `tolerations` untuk menalankan pod `trafiek` di `control-plane`


```yaml
deployment:
  kind: DaemonSet

service:
  spec:
    type: ClusterIP # DaemonSet type ClusterIP

ports:
  web:
    hostPort: 80 # expose port 80
  websecure:
    hostPort: 443 # expose port 443 untuk SSL

nodeSelector: #nodeSelector - jalankan DaemonSet ini hanya di node yang punya label selector ingress-ready: "true"
  ingress-ready: "true"

tolerations: # allow pod untuk berjalan di k8s control-plane, tapi memungkinkan berjalan di worker lain
  - key: node-role.kubernetes.io/control-plane
    operator: Exists
    effect: NoSchedule
```

5. Install traefik dengan custom value yang tadi dibuat

```bash
helm upgrade --install traefik traefik/traefik \
  --namespace traefik \
  --create-namespace \
  -f k8s/traefik-deploy.yaml
```

## 7 - Buat Ingress untuk Flask API

* Di bagian `spec.rules`, pastikan untuk mengkonfigurasi _domain_, _path_, _service backend beserta port-nya_

* baru di apply dengan `kubectl`
