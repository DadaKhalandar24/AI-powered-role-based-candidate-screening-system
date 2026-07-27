# Backend Engineering Knowledge Base

## System Architecture & Distributed Systems

### Microservices vs Monoliths
- **Monolithic Architecture**: Unified deployment artifact where all business modules share memory space and database connections. Simple to develop and deploy early on, but scales poorly across large teams and suffers from tight coupling.
- **Microservices Architecture**: Decouples application domain into independently deployable services communicating over APIs (REST, gRPC, message queues). Offers independent scaling, fault isolation, and technology stack flexibility, but introduces distributed system complexity (network latency, distributed transactions, service discovery).

### CAP Theorem & PACELC Theorem
- **CAP Theorem**: States that a distributed data store can provide at most two of three guarantees:
  - **Consistency**: Every read receives the most recent write or an error.
  - **Availability**: Every request receives a non-error response without guarantee that it contains the most recent write.
  - **Partition Tolerance**: The system continues to operate despite network partitioning between nodes.
- **PACELC Theorem**: Extends CAP theorem. If there is a Partition (**P**), how does the system trade off Availability (**A**) vs Consistency (**C**); Else (**E**), how does the system trade off Latency (**L**) vs Consistency (**C**)?

---

## Database Design & Storage Engines

### Relational (RDBMS) vs Non-Relational (NoSQL)
- **RDBMS (PostgreSQL, MySQL)**: Schema-enforced, supports ACID (Atomicity, Consistency, Isolation, Durability) transactions. Uses SQL for complex joins and relational queries. Ideal for transactional data, financial systems, and structured relations.
- **NoSQL Databases**:
  - **Document Stores (MongoDB)**: Stores hierarchical JSON-like documents. Flexible schema, horizontal partitioning.
  - **Key-Value Stores (Redis)**: Ultra-low latency in-memory data store for caching and pub/sub.
  - **Column-Family Stores (Cassandra)**: Distributed, highly available schema designed for massive write throughput.

### Database Indexing & Query Optimization
- **B-Trees / B+ Trees**: Standard index structure in RDBMS. $O(\log N)$ search, insertion, and deletion. B+ trees store all data values in leaf nodes connected via linked lists, making range queries efficient.
- **LSM-Trees (Log-Structured Merge-Trees)**: Used in write-heavy storage engines (RocksDB, Cassandra). Writes append to an in-memory MemTable and write-ahead log (WAL), then flush sequentially to SSTables on disk.
- **N+1 Query Problem**: Occurs when ORM code fetches an entity and then executes an additional query for each related child item ($1 + N$ queries). Resolved using Eager Loading (`JOIN FETCH`, `selectinload`) or Batch Fetching.

### Database Locking and Concurrency Control
- **Pessimistic Locking**: Locks rows explicitly (`SELECT ... FOR UPDATE`) to prevent concurrent updates. Guarantees safety but reduces concurrency and increases deadlock risk.
- **Optimistic Locking**: Uses version numbers or timestamps. Updates check if the version changed; if so, the transaction fails and retries. High throughput for low-contention workloads.
- **ACID Isolation Levels**: Read Uncommitted (Dirty reads possible), Read Committed (Prevents dirty reads), Repeatable Read (Prevents non-repeatable reads), Serializable (Highest isolation, prevents phantom reads).

---

## API Design & Messaging Systems

### REST vs gRPC vs GraphQL
- **REST (Representational State Transfer)**: Stateless, resource-oriented HTTP endpoints returning JSON/XML. Standardized HTTP verbs (GET, POST, PUT, DELETE, PATCH) and status codes (200, 201, 400, 401, 403, 404, 500).
- **gRPC**: High-performance RPC framework built on HTTP/2 and Protocol Buffers (Protobuf). Binary serialization, lower payload size, built-in multiplexing and bi-directional streaming. Ideal for internal microservice communication.
- **GraphQL**: Query language for APIs allowing clients to request exact fields needed. Eliminates over-fetching and under-fetching, but complicates caching and rate limiting.

### Asynchronous Messaging and Event-Driven Architecture
- **Message Queues (RabbitMQ, SQS)**: Point-to-point or pub/sub messaging where tasks are distributed among consumers. Messages are deleted after acknowledgement.
- **Event Streaming Platforms (Apache Kafka)**: Distributed, append-only log. Events are stored durably and can be replayed by consumer groups maintaining log offsets. Ideal for event sourcing, real-time analytics, and high-throughput pipelines.

---

## Scalability, Caching, & Security

### Caching Strategies
- **Cache-Aside (Lazy Loading)**: Application checks cache; on miss, reads from DB, populates cache, and returns result. Simple, resilient to cache failure, but initial read is slow.
- **Write-Through**: Application writes to cache first, cache synchronously writes to DB. Consistent data, but higher write latency.
- **Write-Back (Write-Behind)**: Application writes to cache, cache asynchronously updates DB in batches. Fast writes, but risks data loss if cache fails before flushing.
- **Cache Invalidation**: Eviction policies include LRU (Least Recently Used), LFU (Least Frequently Used), and TTL (Time-To-Live expiration).

### API Rate Limiting Algorithms
- **Token Bucket**: Tokens are continuously added to a bucket up to capacity. Each request consumes tokens. Supports burst traffic.
- **Leaky Bucket**: Requests enter a queue and are processed at a constant rate. Smooths out traffic spikes.
- **Sliding Window Log / Counter**: Tracks request timestamps in a sliding window to strictly enforce limits across window boundaries.

### Authentication & Authorization
- **JWT (JSON Web Tokens)**: Compact, self-contained stateless tokens signed with HMAC or RSA/ECDSA asymmetric keys. Contains Header, Payload (claims), and Signature. Must be validated on every request without DB lookups.
- **OAuth 2.0 & OIDC**: Open authorization framework defining roles (Resource Owner, Client, Authorization Server, Resource Server) and grant types (Authorization Code with PKCE, Client Credentials).
