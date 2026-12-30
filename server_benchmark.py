import asyncio
import sys
import time
from pathlib import Path
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

load_dotenv(
    Path(__file__).resolve().parent / ".env",
    override=True
)

from tools import (
    data_quality,
    trial_summary,
    portfolio_summary
)

mcp = FastMCP("Clinical Data Product Benchmark")


async def execute_tool(fn, *args):
    start = time.perf_counter()

    print(
        f"Starting {fn.__name__}",
        file=sys.stderr,
        flush=True
    )

    try:
        result = await asyncio.to_thread(fn, *args)

        elapsed = time.perf_counter() - start

        print(
            f"Completed {fn.__name__}: "
            f"{elapsed:.3f} seconds",
            file=sys.stderr,
            flush=True
        )

        return result

    except Exception as e:
        print(
            f"Tool error: {type(e).__name__}",
            file=sys.stderr,
            flush=True
        )
        raise


@mcp.tool(name="data_quality")
async def quality_tool():
    """Return clinical data quality counts."""
    return await execute_tool(data_quality)


@mcp.tool(name="trial_summary")
async def trial_tool(trial_id: str):
    """Return aggregate statistics for a clinical trial."""
    return await execute_tool(trial_summary, trial_id)


@mcp.tool(name="portfolio_summary")
async def portfolio_tool():
    """Return clinical portfolio statistics."""
    return await execute_tool(portfolio_summary)

@mcp.tool()
async def health_check():
    """Check MCP communication without a database connection."""
    return {"status": "healthy"}

if __name__ == "__main__":
    mcp.run(transport="stdio")
