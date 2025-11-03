# k8s_log_fetcher.py
import os
from kubernetes import client, config

def fetch_k8s_logs(namespace="default", pod_name=None, container_name=None, tail_lines=200):
    """
    Fetch logs from a Kubernetes pod.
    If pod_name is None, it fetches logs from all pods in the namespace.
    """
    try:
        # Load kubeconfig (use in local/dev)
        config.load_kube_config()

        v1 = client.CoreV1Api()

        logs = ""

        if pod_name:
            print(f"Fetching logs from pod: {pod_name}")
            logs = v1.read_namespaced_pod_log(
                name=pod_name,
                namespace=namespace,
                container=container_name,
                tail_lines=tail_lines
            )
        else:
            print(f"Fetching logs from all pods in namespace: {namespace}")
            pods = v1.list_namespaced_pod(namespace)
            for pod in pods.items:
                pod_logs = v1.read_namespaced_pod_log(
                    name=pod.metadata.name,
                    namespace=namespace,
                    tail_lines=tail_lines
                )
                logs += f"\n\n--- Logs from {pod.metadata.name} ---\n{pod_logs}"

        # Save logs to your raw_logs folder
        save_path = os.path.join("Data", "raw_logs", f"k8s_logs_{namespace}.log")
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        with open(save_path, "w", encoding="utf-8") as f:
            f.write(logs)

        print(f"✅ Kubernetes logs saved to: {save_path}")
        return save_path

    except Exception as e:
        print(f"❌ Error fetching logs: {e}")
        return None
