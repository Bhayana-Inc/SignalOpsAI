# Memory Leak Investigation

## Symptoms
- Increasing memory usage over time
- OOM (Out of Memory) kills
- Pod restarts with exit code 137
- Slow application performance

## Quick Diagnostics

### 1. Check Current Memory Usage
```bash
# Kubernetes pod memory
kubectl top pods -n production

# Detailed pod metrics
kubectl describe pod <pod-name> -n production | grep -A 5 Memory
```

### 2. Get Heap Dump (Java/JVM)
```bash
# Trigger heap dump
kubectl exec -n production <pod-name> -- jmap -dump:live,format=b,file=/tmp/heap.bin <pid>

# Copy heap dump locally
kubectl cp production/<pod-name>:/tmp/heap.bin ./heap.bin
```

### 3. Profile Memory (Python)
```bash
# Using memory_profiler
kubectl exec -n production <pod-name> -- python -m memory_profiler app.py

# Using py-spy
kubectl exec -n production <pod-name> -- py-spy top --pid <pid>
```

### 4. Check for Common Issues

#### Unbounded Caches
```python
# Bad: Unbounded cache
cache = {}  # Grows forever

# Good: Bounded cache with TTL
from cachetools import TTLCache
cache = TTLCache(maxsize=1000, ttl=300)
```

#### Connection Pool Leaks
```python
# Check for unclosed connections
import psutil
proc = psutil.Process()
print(proc.num_fds())  # Should be relatively stable
```

## Investigation Steps

### 1. Review Recent Code Changes
- Check recent deployments
- Look for new caching logic
- Review data structure changes

### 2. Analyze Memory Growth Pattern
```bash
# Monitor memory over time
watch -n 5 'kubectl top pod <pod-name> -n production'
```

### 3. Common Memory Leak Patterns
- **Circular references** - Objects referencing each other
- **Event listener leaks** - Not removing listeners
- **Cache without eviction** - Unbounded growth
- **Closures holding references** - Captured variables not released

## Mitigation

### Immediate Relief
```yaml
# Increase memory limits temporarily
resources:
  limits:
    memory: "4Gi"
  requests:
    memory: "2Gi"
```

### Restart Pod
```bash
kubectl delete pod <pod-name> -n production
# Let deployment controller recreate it
```

### Enable Memory Profiling
```yaml
# Add profiling endpoint
env:
  - name: ENABLE_PROFILING
    value: "true"
```

## Prevention
1. Regular memory profiling in staging
2. Load testing with memory monitoring
3. Set appropriate memory limits
4. Add memory growth alerting
5. Code review focus on resource management

## Tools
- **Java**: JProfiler, VisualVM, JConsole
- **Python**: memory_profiler, py-spy, tracemalloc
- **Node.js**: heapdump, node --inspect
- **Go**: pprof

## Owner
Platform Team (@platform-team)
