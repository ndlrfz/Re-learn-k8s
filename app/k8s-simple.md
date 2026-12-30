# k8s simple notes

## Run in Docker

Source code
Dockefile

## NodePort

type: NodePort
```
spec:
  selector:
    app: python-api
  type: NodePort
  ports:
  - name: python-api
    protocol: TCP
    port: 80
    targetPort: 80
    nodePort: 30001
```

cara akses:
kubectl get nodes -o wide
curlie http://<IP-NODE>:30001/health

## ClusterIP

type: ClusterIP:
```
spec:
  selector:
    app: python-api
  type: ClusterIP
  ports:
  - name: python-api
    protocol: TCP
    port: 80
    targetPort: 80
```

cara akses:
kubectl get svc -n ns
kubectl port-forward svc/svc port-host:port-k8s -n ns
curlie http://localhost:port-host/

## Step by step run in k8s

Convert to:
namespace
pod
service
Deployment

CONVERT:

1. Buat Namespace #namespace.yaml
2. Buat ConfigMap dan Secret #secret.yaml
3. Buat Service mysql #mysql.yaml
4. Buat StatefuleSet #mysql.yaml
    - definisikan container mysql dan image
    - port yang di pakai
    - env: valueFrom => secretKeyRef dan configMapKeyRef
    - volume
5. volumeClaimTemplates: name, accesModes, storage

6. Buat job migration - jalankan migration script #job-migrate.yaml

7. Buat deployment #api-deployment.yaml
    - container ke:
        name:
        images:
        resources:
        livenessProbe:
        readinessProbe:
        envFrom:
        ports:

## Debug Command Basic

kubectl get xxx
kubectl describe pod nama
kubectl port-forward pod/booksapi-5fdcbf954c-6tx9n 8080:5000 -n booksapp

## Secret dan ConfigMap

1. referensi nama dan key

```yaml
configMapKeyRef:
  name: namaconfigmap
  key: KEY_CONFIGMAP
secretKeyRef:
  name: namasecret
  key: KEY_SECRET
```

2. referensi nama saja

```yaml

configMapRef:
  name: namaconfigmap
secretRef:
  name: namasecret
```


## Skenario CI/CD via GitHub Actions
