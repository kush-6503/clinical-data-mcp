from pathlib import Path
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

load_dotenv(Path(__file__).resolve().parent / ".env")

from tools import data_quality, trial_summary, portfolio_summary

mcp = FastMCP("Clinical Data Product")

mcp.tool()(data_quality)
mcp.tool()(trial_summary)
mcp.tool()(portfolio_summary)

if __name__ == "__main__":
    mcp.run(transport="stdio")
