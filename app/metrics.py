from prometheus_client import Counter, Histogram


# Domain/business metrics

# Number of user login attempts, labeled by outcome
login_attempts_total = Counter(
    "login_attempts_total",
    "Total number of login attempts",
    labelnames=("outcome",),
)

# Number of users registered
users_registered_total = Counter(
    "users_registered_total",
    "Total number of users registered",
)

# Number of short links created
links_created_total = Counter(
    "links_created_total",
    "Total number of short links created",
)

# Number of redirect requests, labeled by result
redirects_total = Counter(
    "redirects_total",
    "Total number of redirect requests",
    labelnames=("result",),
)

# Optional: measure custom latency around redirect processing
redirect_processing_seconds = Histogram(
    "redirect_processing_seconds",
    "Time spent processing redirect business logic (excluding HTTP framework latency)",
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0),
)

# Cache metrics
cache_hits_total = Counter(
    "cache_hits_total",
    "Total cache hits for short code lookups",
)

cache_misses_total = Counter(
    "cache_misses_total",
    "Total cache misses for short code lookups",
)


