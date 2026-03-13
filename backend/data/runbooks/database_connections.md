# Database Connection Pool Exhaustion

## Symptoms
- "Too many connections" errors in application logs
- Slow database queries
- Application timeouts
- Connection wait time increasing

## Immediate Actions

### 1. Check Current Connections
```sql
-- PostgreSQL
SELECT count(*) FROM pg_stat_activity;
SELECT state, count(*) FROM pg_stat_activity GROUP BY state;

-- MySQL
SHOW PROCESSLIST;
SELECT COUNT(*) FROM information_schema.PROCESSLIST;
```

### 2. Identify Connection Hogs
```sql
-- PostgreSQL
SELECT pid, usename, application_name, state, query_start, state_change
FROM pg_stat_activity
WHERE state = 'idle'
ORDER BY state_change;
```

### 3. Emergency Connection Increase
```bash
# Temporarily increase max connections (PostgreSQL)
ALTER SYSTEM SET max_connections = 500;
SELECT pg_reload_conf();
```

### 4. Kill Idle Connections
```sql
-- Kill idle connections older than 5 minutes
SELECT pg_terminate_backend(pid)
FROM pg_stat_activity
WHERE state = 'idle'
AND state_change < NOW() - INTERVAL '5 minutes';
```

## Root Cause Investigation

### Common Causes
1. **Connection leaks** - Application not closing connections
2. **Connection timeout too high** - Idle connections not being recycled
3. **Thundering herd** - Too many services connecting simultaneously
4. **Missing connection pooling** - Each request opens new connection

### Check Application Connection Pool Settings
```python
# Django settings
DATABASES = {
    'default': {
        'CONN_MAX_AGE': 600,  # Connection persistence
        'OPTIONS': {
            'pool_size': 20,   # Max connections per worker
            'max_overflow': 10
        }
    }
}
```

## Long-term Solutions
1. Implement connection pooling (PgBouncer, ProxySQL)
2. Set appropriate connection timeouts
3. Monitor connection usage metrics
4. Add connection pool size alerting
5. Review application connection management

## Monitoring Queries
```sql
-- Monitor connection usage over time
SELECT now(), count(*) as total_connections,
       count(*) FILTER (WHERE state = 'active') as active,
       count(*) FILTER (WHERE state = 'idle') as idle
FROM pg_stat_activity;
```

## Owner
Database Team (@db-team)
