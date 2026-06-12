"""
Challenge 3: Re-implement Reference Tools from Scratch

This file provides a standalone order agent with dependency-injected tools.
The focus of this challenge is re-implementing:
- send_order_update
- search_orders
"""

import os
import logging
from dotenv import load_dotenv
from pydantic import BaseModel
from pydantic_ai import Agent, RunContext

from dependencies import AgentDependencies

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


class OrderInfo(BaseModel):
    """Order information model."""

    order_id: str
    status: str
    customer_email: str
    total: float
    created_at: str = ""


order_agent = Agent(
    os.getenv("AI_MODEL", "openai:gpt-5.4-mini"),
    deps_type=AgentDependencies,
    system_prompt=(
        "You are an order management agent for an e-commerce platform. "
        "Use tools to look up orders, search customer orders, and send updates."
    ),
)


@order_agent.tool
async def get_order(ctx: RunContext[AgentDependencies], order_id: str) -> OrderInfo:
    """Lookup an order by ID using cache-aside behavior."""
    cache_key = f"order:{order_id}"

    cached = await ctx.deps.cache.get(cache_key)
    if cached:
        return OrderInfo(**cached)

    results = await ctx.deps.database.query(
        "SELECT * FROM orders WHERE id = :id", {"id": order_id}
    )

    if not results:
        raise ValueError(f"Order {order_id} not found")

    row = results[0]
    order = OrderInfo(
        order_id=row["id"],
        status=row["status"],
        customer_email=row["customer_email"],
        total=row["total"],
        created_at=row.get("created_at", ""),
    )

    await ctx.deps.cache.set(cache_key, order.model_dump())
    return order


@order_agent.tool
async def send_order_update(
    ctx: RunContext[AgentDependencies], order_id: str, message: str
) -> bool:
    """
    Send order update email to the order's customer.

    Re-implemented from scratch using dependency injection pattern.
    """
    order = await get_order(ctx, order_id)

    if not ctx.deps.config.get_feature("email_notifications", True):
        return False

    return await ctx.deps.email.send(
        to=order.customer_email,
        subject=f"Order {order_id} Update",
        body=message,
    )


@order_agent.tool
async def search_orders(
    ctx: RunContext[AgentDependencies], customer_email: str
) -> list[OrderInfo]:
    """
    Search all orders for a customer email.

    Re-implemented from scratch using dependency injection pattern.
    """
    results = await ctx.deps.database.query(
        "SELECT * FROM orders WHERE customer_email = :email",
        {"email": customer_email},
    )

    return [
        OrderInfo(
            order_id=row["id"],
            status=row["status"],
            customer_email=row["customer_email"],
            total=row["total"],
            created_at=row.get("created_at", ""),
        )
        for row in results
    ]


async def process_order_query(query: str, deps: AgentDependencies) -> str:
    """Run a user query through the challenge 3 agent."""
    result = await order_agent.run(query, deps=deps)
    return result.output


async def main():
    """Optional demo run for challenge 3."""
    from factory import DependencyFactory

    factory = DependencyFactory()
    try:
        deps = await factory.create_dependencies()
        queries = [
            "What's the status of order ORD-12345?",
            "Send an update about order ORD-12345 saying it will arrive tomorrow",
            "Show all orders for customer@example.com",
        ]

        for query in queries:
            print(f"\nQuery: {query}")
            response = await process_order_query(query, deps)
            print(f"Response: {response}")
    finally:
        await factory.shutdown()


if __name__ == "__main__":
    import asyncio

    asyncio.run(main())
