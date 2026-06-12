#### cd LabFiles/managing-dependencies-in-agent-applications
## LAB 7


#### 7.6. Getting Started
Set Up Your Environment
Navigate to the lab files directory:

cd LabFiles/managing-dependencies-in-agent-applications
Install Dependencies with UV
Sync the project dependencies:

uv sync
Validation Checkpoint: You should see messages indicating successful installation of all packages with no errors.

Configure API Credentials
Create a .env file from the example:

cp .env.example .env
Edit .env and add your OpenAI API key. The file provides reasonable defaults for the other variables (model name, database URL, cache host/port, email settings, environment flags).

Review the Starter Files
Your lab directory contains several starter files. Open and read each one so you know what is already available:

dependencies.py — Five dataclasses that model the injected resources: DatabaseConnection, CacheClient, EmailService, AppConfig, and a container AgentDependencies. Each class provides the async methods your agent tools will call (for example database.query(), cache.get()/cache.set(), email.send(), config.get_feature()).

database.py — A DatabasePool class that manages a pool of DatabaseConnection instances with initialize(), shutdown(), and an async get_connection() context manager.

factory.py — A DependencyFactory that reads environment variables, creates the database pool, cache client, email service, and config, and wraps them in an AgentDependencies container. Also exposes shutdown() for cleanup.

agent.py — Core Lab scaffolding: an OrderInfo Pydantic model, an order_agent already constructed with deps_type=AgentDependencies and a system prompt, a reference check_feature_enabled() tool, two fully implemented reference tools (send_order_update(), search_orders()) you can read to see the DI pattern, one tool stub (get_order()) marked # YOUR CODE HERE, a process_order_query() helper stub, and an empty main().

test_agent.py — A complete pytest suite that uses MockDatabase, MockCache, and MockEmail to test the tools you will write. Run it to verify your implementation.

challenge1_scoped_dependencies.py — Challenge 1 scaffolding: a DependencyScope enum, a DependencyRegistration dataclass, and a ScopedDependencyContainer with register(), _create_instance(), end_request(), and _dispose_instance() already implemented. Methods marked # YOUR CODE HERE are for you to complete.

challenge2_ioc_container.py — Challenge 2 scaffolding: a Lifetime enum, ServiceDescriptor dataclass, CircularDependencyError, and an IoCContainer with register_singleton(), register_transient(), register_instance(), dispose(), and _dispose_instance() already implemented. Sample interfaces (ILogger, IDatabase, ICache) and implementations are provided.


-------------------------------------------

### 7.7. Core Lab: Implement the Order Agent Tools
All of your Core Lab work happens inside agent.py. The agent, the OrderInfo output model, the system prompt, and the tool signatures are already provided. Each tool takes ctx: RunContext[AgentDependencies] as its first parameter and reaches injected resources through ctx.deps.database, ctx.deps.cache, ctx.deps.email, and ctx.deps.config. A complete check_feature_enabled() tool is included as a reference example, and two additional reference tools (send_order_update() and search_orders()) are fully implemented so you can see the DI pattern applied to different resources.

Review the reference tools
Open agent.py and read the three completed tools (check_feature_enabled, send_order_update, search_orders). Note how each one accepts ctx: RunContext[AgentDependencies] and accesses ctx.deps.config, ctx.deps.email, and ctx.deps.database. You will follow the same pattern for the tool you implement next.

Implement get_order()
Fill in the body of the get_order tool so it implements a cache-aside lookup pattern.

Your Task:

Build a cache key from the incoming order_id (use a namespace prefix such as order: so different keys don’t collide)

Check the cache first via ctx.deps.cache.get(); if the value is present, convert it back into an OrderInfo and return it immediately

On cache miss, call ctx.deps.database.query() with a SQL statement that selects by id and a params dict containing the order_id

If the database returns an empty list, raise ValueError with a message that mentions the missing order_id

Otherwise, construct an OrderInfo from the first row (fields: id, status, customer_email, total, created_at)

Populate the cache with order.model_dump() before returning, so the next call is a cache hit

Validation Checkpoint: After completing this task, the test_get_order_cache_miss and test_get_order_cache_hit tests in test_agent.py should pass.

Implement process_order_query()
Inside process_order_query(), call order_agent.run() with the query and the deps argument, then return its .output.

Implement main()
Your Task inside main():

Instantiate DependencyFactory() (already imported for you)

Inside a try/finally, call factory.create_dependencies() to get an AgentDependencies instance

Send one or two sample queries through process_order_query() to exercise the tools (for example, an order status question). Print each query and the response

In the finally branch, call factory.shutdown() so the database pool is closed

Validation Checkpoint: Run the agent end-to-end:

uv run agent.py
You should see initialization logs, the agent calling tools to answer each query, and clean shutdown of the database pool.

Run the test suite
With the three tasks complete, run the provided test suite:

uv run pytest test_agent.py -v
Validation Checkpoint: All tests should pass — cache hit, cache miss, email send, feature-disabled, feature-flag check, dependency isolation, concurrent requests, order-not-found, database-error, and cache operations.

-----------------------------------------

### uv run agent.py
c:\LabFiles\GAI-2109\LabFiles\managing-dependencies-in-agent-applications\.venv\Lib\site-packages\pydantic_ai\agent\__init__.py:415: PydanticAIDeprecationWarning: In v2.0, 'openai:' will resolve to the OpenAI Responses API by default. Use 'openai-chat:' to keep current Chat Completions behavior, or 'openai-responses:' to opt in early.
  self._model = models.infer_model(model)
2026-06-12 01:02:14,568 - factory - INFO - Initializing database pool
2026-06-12 01:02:14,568 - database - INFO - Initializing database pool (size=10)
2026-06-12 01:02:14,568 - dependencies - INFO - Database connection initialized: sqlite:///:memory:
2026-06-12 01:02:14,570 - dependencies - INFO - Database connection initialized: sqlite:///:memory:
2026-06-12 01:02:14,570 - dependencies - INFO - Database connection initialized: sqlite:///:memory:
2026-06-12 01:02:14,570 - dependencies - INFO - Database connection initialized: sqlite:///:memory:
2026-06-12 01:02:14,571 - dependencies - INFO - Database connection initialized: sqlite:///:memory:
2026-06-12 01:02:14,571 - dependencies - INFO - Database connection initialized: sqlite:///:memory:
2026-06-12 01:02:14,572 - dependencies - INFO - Database connection initialized: sqlite:///:memory:
2026-06-12 01:02:14,572 - dependencies - INFO - Database connection initialized: sqlite:///:memory:
2026-06-12 01:02:14,572 - dependencies - INFO - Database connection initialized: sqlite:///:memory:
2026-06-12 01:02:14,572 - dependencies - INFO - Database connection initialized: sqlite:///:memory:
2026-06-12 01:02:14,572 - database - INFO - Database pool initialized successfully
2026-06-12 01:02:14,572 - dependencies - INFO - Cache client initialized: localhost:6379
2026-06-12 01:02:14,572 - factory - INFO - Dependencies created successfully

Query: What's the status of order ORD-12345?
2026-06-12 01:02:14,573 - __main__ - INFO - Processing query: What's the status of order ORD-12345?
2026-06-12 01:02:19,846 - httpx - INFO - HTTP Request: POST https://api.openai.com/v1/chat/completions "HTTP/1.1 200 OK"
2026-06-12 01:02:19,864 - __main__ - INFO - Looking up order: ORD-12345
2026-06-12 01:02:19,864 - __main__ - INFO - Cache miss for order ORD-12345, querying database
2026-06-12 01:02:19,864 - __main__ - INFO - Cached order ORD-12345
2026-06-12 01:02:20,809 - httpx - INFO - HTTP Request: POST https://api.openai.com/v1/chat/completions "HTTP/1.1 200 OK"
2026-06-12 01:02:20,812 - __main__ - INFO - Query processed successfully
Response: Order **ORD-12345** is **shipped**.

A few details:
- **Order ID:** ORD-12345
- **Status:** Shipped
- **Total:** $99.99
- **Placed on:** 2026-04-01 10:00 UTC

If you'd like, I can also help you send an update to the customer.
--------------------------------------------------------------------------------

Query: Send an update about order ORD-12345 saying it will arrive tomorrow
2026-06-12 01:02:20,813 - __main__ - INFO - Processing query: Send an update about order ORD-12345 saying it will arrive tomorrow
2026-06-12 01:02:21,390 - httpx - INFO - HTTP Request: POST https://api.openai.com/v1/chat/completions "HTTP/1.1 200 OK"
2026-06-12 01:02:21,392 - __main__ - INFO - Looking up order: ORD-12345
2026-06-12 01:02:21,392 - __main__ - INFO - Order ORD-12345 found in cache
2026-06-12 01:02:22,130 - httpx - INFO - HTTP Request: POST https://api.openai.com/v1/chat/completions "HTTP/1.1 200 OK"
2026-06-12 01:02:22,133 - __main__ - INFO - Sending update for order ORD-12345
2026-06-12 01:02:22,133 - __main__ - INFO - Looking up order: ORD-12345
2026-06-12 01:02:22,133 - __main__ - INFO - Order ORD-12345 found in cache
2026-06-12 01:02:22,133 - dependencies - INFO - Sending email to customer@example.com: Order ORD-12345 Update
2026-06-12 01:02:22,133 - __main__ - INFO - Email sent to customer@example.com: True
2026-06-12 01:02:22,831 - httpx - INFO - HTTP Request: POST https://api.openai.com/v1/chat/completions "HTTP/1.1 200 OK"
2026-06-12 01:02:22,833 - __main__ - INFO - Query processed successfully
Response: Done — I sent the update for order ORD-12345 letting the customer know it will arrive tomorrow.
--------------------------------------------------------------------------------
2026-06-12 01:02:22,833 - factory - INFO - Shutting down dependency factory
2026-06-12 01:02:22,833 - database - INFO - Shutting down database pool
2026-06-12 01:02:22,833 - dependencies - INFO - Database connection closed
2026-06-12 01:02:22,833 - dependencies - INFO - Database connection closed
2026-06-12 01:02:22,833 - dependencies - INFO - Database connection closed
2026-06-12 01:02:22,833 - dependencies - INFO - Database connection closed
2026-06-12 01:02:22,833 - dependencies - INFO - Database connection closed
2026-06-12 01:02:22,833 - dependencies - INFO - Database connection closed
2026-06-12 01:02:22,833 - dependencies - INFO - Database connection closed
2026-06-12 01:02:22,833 - dependencies - INFO - Database connection closed
2026-06-12 01:02:22,833 - dependencies - INFO - Database connection closed
2026-06-12 01:02:22,833 - dependencies - INFO - Database connection closed
2026-06-12 01:02:22,833 - database - INFO - Database pool shutdown complete
2026-06-12 01:02:22,833 - factory - INFO - Dependency factory shutdown complete


--------------------

###7.8. Challenge 1: Implement Scoped Dependencies
Open the provided challenge1_scoped_dependencies.py file. It contains the starter scaffolding: a DependencyScope enum with three values (SINGLETON, REQUEST, TRANSIENT), a generic DependencyRegistration dataclass, and a ScopedDependencyContainer with several methods already implemented (register, _create_instance, end_request, _dispose_instance). The methods you must complete are marked # YOUR CODE HERE. Sample service classes (DatabaseService, RequestContext, Logger) are provided to exercise each scope.

Goal: Complete the container so that resolving a dependency returns the right instance for its scope — one shared instance for singletons, one per active request for request scope, and a fresh instance every call for transient scope.

Hints:

Singleton — cache the first created instance on the registration and reuse it forever

Request — cache the instance on the container under the request’s lifetime and clear that cache when a new request begins

Transient — never cache; create a new instance on every call

_create_instance() already handles both sync and async factories for you

Your Task inside resolve():

Raise ValueError if the name has not been registered

Look up the registration and branch on its scope, handing off to _create_instance() when a new instance is needed

Return the singleton, request-scoped, or transient instance as appropriate

Your Task inside begin_request():

Increment the internal request counter

Reset the per-request instance cache so a fresh set of request-scoped dependencies is created next time

Your Task inside dispose():

Iterate over every registration and, for any singleton that has been instantiated, call _dispose_instance()

Do the same for any request-scoped instances still cached

Finally, clear the registrations and the request cache

Your Task inside example_usage():

Instantiate the container and register DatabaseService as SINGLETON, RequestContext as REQUEST, and Logger as TRANSIENT

Begin a request, resolve each dependency twice, and print whether the two results share the same instance_id — singleton and request should match, transient should not

End the request, begin a second one, and resolve again to show that the singleton persists across requests while request-scoped instances do not

Call await container.dispose() at the end for cleanup

Approach: See presentation module for dependency scoping patterns.

Validation: Running uv run challenge1_scoped_dependencies.py should print comparisons showing singleton equality across both requests, request-scope equality within a request but not across, and a transient instance count equal to the number of resolve() calls for Logger.

---------------------------

#### uv run challenge1_scoped_dependencies.py
2026-06-12 01:08:13,812 - INFO - Registering 'database' with scope singleton
2026-06-12 01:08:13,812 - INFO - Registering 'context' with scope request
2026-06-12 01:08:13,813 - INFO - Registering 'logger' with scope transient

=== First Request ===
2026-06-12 01:08:13,813 - INFO - DatabaseService created (instance #1)
2026-06-12 01:08:13,813 - INFO - RequestContext created (instance #1)
2026-06-12 01:08:13,813 - INFO - Logger created (instance #1)
2026-06-12 01:08:13,813 - INFO - Logger created (instance #2)
Database instances same: True
Context instances same: True
Logger instances same: False

=== Second Request ===
2026-06-12 01:08:13,813 - INFO - RequestContext created (instance #2)
2026-06-12 01:08:13,813 - INFO - Logger created (instance #3)
Database same as request 1: True
Context same as request 1: False
Logger instance count: 3
2026-06-12 01:08:13,813 - INFO - DatabaseService #1 disposed


-----------------------------


###7.9. Challenge 2: Build an IoC Container
Open the provided challenge2_ioc_container.py file. It contains the starter scaffolding: a Lifetime enum, a ServiceDescriptor dataclass, a CircularDependencyError exception, and an IoCContainer with register_singleton(), register_transient(), register_instance(), dispose(), and _dispose_instance() already implemented. Sample interfaces (ILogger, IDatabase, ICache) and implementations (ConsoleLogger, SqlDatabase, MemoryCache, OrderService) are provided so you can demonstrate automatic resolution.

Goal: Register services and resolve them automatically using constructor type hints, with proper lifetime handling and circular-dependency detection.

Hints:

Keep a set of "currently resolving" types on the container so you can detect cycles

For singletons, cache the instance on the descriptor after the first build

Use inspect.signature() and a parameter’s annotation to learn what types a constructor needs

dispose() is already implemented and will call dispose() or close() on your singletons for you

Your Task inside resolve():

Raise ValueError if the service type is not registered

If the descriptor is a singleton with a cached instance, return it directly

If the service type is already in the "resolving" set, raise CircularDependencyError with a message that shows the chain

Otherwise, mark the type as resolving, delegate to _create_instance(), cache the result if the lifetime is singleton, and remove the marker in a finally block

Your Task inside _create_instance():

If the implementation is a callable but not a class (a factory function), invoke it, await if it returned a coroutine, and return the result

Otherwise, introspect the constructor signature, skip self, and for each parameter that has a type annotation, recursively await self.resolve(annotation) and collect the results as keyword arguments

Instantiate the class with those kwargs and return the instance

Your Task inside OrderService.get_order():

Try the cache first, returning any hit immediately

On miss, call self.database.query() with a SQL string that references the order_id, store the result in the cache under order_id, and return it

Your Task inside example_usage():

Instantiate the container and register ILogger, IDatabase, and ICache as singletons (with their respective concrete implementations) and OrderService as transient

Resolve OrderService twice and print whether the two logger, database, and service instances are the same — singletons should match, the service itself should not

Call await container.dispose() at the end

Your Task inside test_circular_dependency():

Create a container, register two transient classes whose constructors reference each other, and call resolve() on one of them

The call must raise CircularDependencyError; catch it and print a confirmation

Approach: See presentation module for IoC container implementation.

Validation: Running uv run challenge2_ioc_container.py should print the resolution output followed by a confirmation that the circular-dependency case was detected


------------------

### uv run challenge2_ioc_container.py

================================================================================
IoC Container with Automatic Dependency Resolution
================================================================================
INFO - Registering singleton: ILogger
INFO - Registering singleton: IDatabase
INFO - Registering singleton: ICache
INFO - Registering transient: OrderService
INFO - ConsoleLogger created
[LOG] SqlDatabase initialized
[LOG] MemoryCache initialized
[LOG] OrderService initialized
[LOG] OrderService initialized

Resolution Results
Logger same instance: True
Database same instance: True
Service same instance: False
INFO - Disposing container
[LOG] SqlDatabase disposed
INFO - Registering transient: ServiceA
INFO - Registering transient: ServiceB

Circular dependency detected successfully
Details: Circular dependency detected: ServiceA -> ServiceB -> ServiceA


-------------------------


#### 7.10. Challenge 3: Re-implement the Reference Tools from Scratch
The Core Lab provides send_order_update() and search_orders() as fully implemented reference tools so you can see the DI pattern applied to different resources. For additional practice, delete the bodies of those two tools and re-implement them yourself without peeking.

Your Task for send_order_update():

Call get_order() (reusing the tool you implemented) to retrieve the order — this also warms the cache

Check the email_notifications feature flag via ctx.deps.config.get_feature(); if disabled, return False without sending

Otherwise call ctx.deps.email.send() with the recipient email from the order, a subject that includes the order_id, and the message argument as the body

Return the boolean result of the send call

Your Task for search_orders():

Call ctx.deps.database.query() with a SQL statement that selects orders by customer email and a params dict containing the customer_email argument

Convert each row in the result into an OrderInfo (same fields as get_order) and return the list

Validation: After completing this challenge, test_send_order_update and test_send_order_update_feature_disabled should still pass, and the agent should be able to answer queries that require either tool.


-------------------


### uv run challenge3.py
c:\LabFiles\GAI-2109\LabFiles\managing-dependencies-in-agent-applications\.venv\Lib\site-packages\pydantic_ai\agent\__init__.py:415: PydanticAIDeprecationWarning: In v2.0, 'openai:' will resolve to the OpenAI Responses API by default. Use 'openai-chat:' to keep current Chat Completions behavior, or 'openai-responses:' to opt in early.
  self._model = models.infer_model(model)
2026-06-12 01:24:22,760 - factory - INFO - Initializing database pool
2026-06-12 01:24:22,760 - database - INFO - Initializing database pool (size=10)
2026-06-12 01:24:22,761 - dependencies - INFO - Database connection initialized: sqlite:///:memory:
2026-06-12 01:24:22,761 - dependencies - INFO - Database connection initialized: sqlite:///:memory:
2026-06-12 01:24:22,761 - dependencies - INFO - Database connection initialized: sqlite:///:memory:
2026-06-12 01:24:22,761 - dependencies - INFO - Database connection initialized: sqlite:///:memory:
2026-06-12 01:24:22,761 - dependencies - INFO - Database connection initialized: sqlite:///:memory:
2026-06-12 01:24:22,761 - dependencies - INFO - Database connection initialized: sqlite:///:memory:
2026-06-12 01:24:22,761 - dependencies - INFO - Database connection initialized: sqlite:///:memory:
2026-06-12 01:24:22,762 - dependencies - INFO - Database connection initialized: sqlite:///:memory:
2026-06-12 01:24:22,762 - dependencies - INFO - Database connection initialized: sqlite:///:memory:
2026-06-12 01:24:22,762 - dependencies - INFO - Database connection initialized: sqlite:///:memory:
2026-06-12 01:24:22,762 - database - INFO - Database pool initialized successfully
2026-06-12 01:24:22,763 - dependencies - INFO - Cache client initialized: localhost:6379
2026-06-12 01:24:22,763 - factory - INFO - Dependencies created successfully

Query: What's the status of order ORD-12345?
2026-06-12 01:24:24,812 - httpx - INFO - HTTP Request: POST https://api.openai.com/v1/chat/completions "HTTP/1.1 200 OK"
2026-06-12 01:24:25,712 - httpx - INFO - HTTP Request: POST https://api.openai.com/v1/chat/completions "HTTP/1.1 200 OK"
Response: Order **ORD-12345** is currently **shipped**.

If you’d like, I can also help you check related details or send an update to the customer.

Query: Send an update about order ORD-12345 saying it will arrive tomorrow
2026-06-12 01:24:26,364 - httpx - INFO - HTTP Request: POST https://api.openai.com/v1/chat/completions "HTTP/1.1 200 OK"
2026-06-12 01:24:26,367 - dependencies - INFO - Sending email to customer@example.com: Order ORD-12345 Update
2026-06-12 01:24:27,019 - httpx - INFO - HTTP Request: POST https://api.openai.com/v1/chat/completions "HTTP/1.1 200 OK"
Response: Done — I sent the update for order ORD-12345 saying it will arrive tomorrow.

Query: Show all orders for customer@example.com
2026-06-12 01:24:27,845 - httpx - INFO - HTTP Request: POST https://api.openai.com/v1/chat/completions "HTTP/1.1 200 OK"
2026-06-12 01:24:28,648 - httpx - INFO - HTTP Request: POST https://api.openai.com/v1/chat/completions "HTTP/1.1 200 OK"
Response: Here are the orders for customer@example.com:

- ORD-123 — shipped — $99.99 — created 2026-04-01T10:00:00Z
2026-06-12 01:24:28,650 - factory - INFO - Shutting down dependency factory
2026-06-12 01:24:28,650 - database - INFO - Shutting down database pool
2026-06-12 01:24:28,650 - dependencies - INFO - Database connection closed
2026-06-12 01:24:28,650 - dependencies - INFO - Database connection closed
2026-06-12 01:24:28,650 - dependencies - INFO - Database connection closed
2026-06-12 01:24:28,650 - dependencies - INFO - Database connection closed
2026-06-12 01:24:28,650 - dependencies - INFO - Database connection closed
2026-06-12 01:24:28,650 - dependencies - INFO - Database connection closed
2026-06-12 01:24:28,650 - dependencies - INFO - Database connection closed
2026-06-12 01:24:28,650 - dependencies - INFO - Database connection closed
2026-06-12 01:24:28,650 - dependencies - INFO - Database connection closed
2026-06-12 01:24:28,650 - dependencies - INFO - Database connection closed
2026-06-12 01:24:28,650 - database - INFO - Database pool shutdown complete
2026-06-12 01:24:28,652 - factory - INFO - Dependency factory shutdown complete


--------------------

###7.11. Next Steps
Explore Further:

Implement advanced dependency scoping

Build IoC container with auto-resolution

Add health checks for dependencies

Implement dependency monitoring