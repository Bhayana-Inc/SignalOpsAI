# Deployment Rollback Runbook

## When to Use
Use this runbook when a recent deployment has caused service degradation or errors.

## Symptoms
- Increased error rates immediately following deployment
- 502/503 errors from load balancer
- Service health checks failing
- Customer reports of broken functionality

## Quick Actions

### 1. Verify Deployment Timing
```bash
# Check recent deployments
kubectl get deployments -n production --sort-by=.metadata.creationTimestamp
```

### 2. Check Error Logs
```bash
# View recent error logs
kubectl logs -n production deployment/api-gateway --tail=100 | grep ERROR
```

### 3. Initiate Rollback
```bash
# Rollback to previous version
kubectl rollout undo deployment/api-gateway -n production

# Monitor rollback progress
kubectl rollout status deployment/api-gateway -n production
```

### 4. Verify Health
```bash
# Check pod status
kubectl get pods -n production -l app=api-gateway

# Verify service endpoints
curl https://api.example.com/health
```

## Post-Rollback
1. Monitor error rates for 15 minutes
2. Notify stakeholders of rollback
3. Schedule postmortem
4. Investigate root cause in staging environment

## Related Incidents
- INC-2024-03: Auth service memory leak required rollback
- INC-2024-01: Database migration broke API compatibility

## Owner
Platform Team (@platform-team)
