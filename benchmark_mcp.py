import os
import asyncio
import sys
import time
import statistics
from pathlib import Path

from dotenv import load_dotenv
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


PROJECT_DIR = Path(__file__).resolve().parent
LOG_FILE = PROJECT_DIR / "mcp_debug.log"

# Load Databricks environment variables
load_dotenv(PROJECT_DIR / ".env", override=True)

TIMEOUT = 60
RUNS = 10


async def benchmark():

    print("Starting MCP performance benchmark...")
    print("Project directory:", PROJECT_DIR)
    print("Backend:", os.getenv("CLINICAL_BACKEND"))

    print(
        "Databricks token configured:",
        bool(os.getenv("DATABRICKS_TOKEN"))
    )

    # Use the separate diagnostic MCP server
    server_path = PROJECT_DIR / "server_benchmark.py"

    if not server_path.exists():
        print("ERROR: server_benchmark.py does not exist.")
        return

    params = StdioServerParameters(
        command=sys.executable,
        args=[
            "-u",
            str(server_path)
        ],
        env=os.environ.copy(),
        cwd=str(PROJECT_DIR)
    )

    print("\nStarting diagnostic MCP server...")
    print("Server:", server_path.name)
    print("Diagnostic log:", LOG_FILE)

    # Capture server-side diagnostic messages
    with open(LOG_FILE, "w", encoding="utf-8") as log_file:

        async with stdio_client(
            params,
            errlog=log_file
        ) as (read, write):

            async with ClientSession(read, write) as session:

                print("Initializing MCP session...")

                await asyncio.wait_for(
                    session.initialize(),
                    timeout=TIMEOUT
                )

                print("MCP session initialized successfully.")

                available = await asyncio.wait_for(
                    session.list_tools(),
                    timeout=TIMEOUT
                )

                print("\nAvailable MCP tools:")

                for tool in available.tools:
                    print("-", tool.name)

                # ----------------------------------------
                # STEP 1: MCP HEALTH CHECK
                # ----------------------------------------

                print("\n" + "=" * 50)
                print("MCP COMMUNICATION HEALTH CHECK")
                print("=" * 50)

                print(
                    "Executing health check...",
                    flush=True
                )

                try:

                    start = time.perf_counter()

                    result = await asyncio.wait_for(
                        session.call_tool("health_check", {}),
                        timeout=TIMEOUT
                    )

                    health_time = time.perf_counter() - start

                    if result.isError:

                        print("Health check FAILED.")
                        print(result.content)
                        return

                    print("Health check PASSED.")

                    print(
                        "Health check result:",
                        result.content
                    )

                    print(
                        f"Health check latency: "
                        f"{health_time * 1000:.2f} ms"
                    )

                except asyncio.TimeoutError:

                    print(
                        f"Health check timed out after "
                        f"{TIMEOUT} seconds."
                    )

                    print(
                        "MCP health check failed without "
                        "accessing Databricks."
                    )

                    return

                except Exception as e:

                    print(
                        "Health check error:",
                        type(e).__name__
                    )

                    return

                # ----------------------------------------
                # STEP 2: DATABRICKS MCP TOOL BENCHMARK
                # ----------------------------------------

                tests = [
                    ("data_quality", {}),
                    ("trial_summary", {"trial_id": "T01"}),
                    ("portfolio_summary", {})
                ]

                all_times = []

                for name, args in tests:

                    print("\n" + "=" * 50)
                    print(f"Benchmarking {name}")
                    print("=" * 50)

                    print(
                        "Executing warm-up call...",
                        flush=True
                    )

                    try:

                        start = time.perf_counter()

                        result = await asyncio.wait_for(
                            session.call_tool(name, args),
                            timeout=TIMEOUT
                        )

                        warmup_time = (
                            time.perf_counter() - start
                        )

                        if result.isError:

                            print("Warm-up failed:", name)
                            print(result.content)
                            continue

                        print(
                            f"Warm-up successful: "
                            f"{warmup_time:.3f} seconds"
                        )

                        print(
                            "Warm-up result:",
                            result.content
                        )

                    except asyncio.TimeoutError:

                        print(
                            f"Warm-up timed out after "
                            f"{TIMEOUT} seconds."
                        )

                        print(
                            "Health check passed, but the "
                            "database-backed MCP tool timed out."
                        )

                        print(
                            "Check mcp_debug.log "
                            "for server-side diagnostics."
                        )

                        print(
                            "Stopping benchmark for diagnosis."
                        )

                        return

                    except Exception as e:

                        print(
                            "Warm-up error:",
                            type(e).__name__
                        )

                        print("Check mcp_debug.log.")

                        return

                    times = []

                    for i in range(RUNS):

                        print(
                            f"Executing run {i + 1}/{RUNS}...",
                            flush=True
                        )

                        try:

                            start = time.perf_counter()

                            result = await asyncio.wait_for(
                                session.call_tool(name, args),
                                timeout=TIMEOUT
                            )

                            elapsed = (
                                time.perf_counter() - start
                            )

                            if result.isError:

                                print(f"Run {i + 1}: FAILED")
                                print(result.content)
                                continue

                            times.append(elapsed)
                            all_times.append(elapsed)

                            print(
                                f"Run {i + 1}: "
                                f"{elapsed:.3f} seconds"
                            )

                        except asyncio.TimeoutError:

                            print(
                                f"Run {i + 1}: TIMED OUT"
                            )

                            print("Check mcp_debug.log.")

                            print(
                                "Stopping benchmark for diagnosis."
                            )

                            return

                        except Exception as e:

                            print(
                                f"Run {i + 1}:",
                                type(e).__name__
                            )

                            print("Check mcp_debug.log.")

                            return

                    # Individual tool performance
                    if times:

                        print("\nRESULTS:", name)

                        print(
                            "Successful runs:",
                            len(times),
                            "/",
                            RUNS
                        )

                        print(
                            f"Average: "
                            f"{statistics.mean(times):.3f} sec"
                        )

                        print(
                            f"Average latency: "
                            f"{statistics.mean(times) * 1000:.2f} ms"
                        )

                        print(
                            f"Median: "
                            f"{statistics.median(times):.3f} sec"
                        )

                        print(
                            f"Minimum: {min(times):.3f} sec"
                        )

                        print(
                            f"Maximum: {max(times):.3f} sec"
                        )

                        print(
                            "Sub-second calls:",
                            sum(t < 1 for t in times),
                            "/",
                            len(times)
                        )

                # ----------------------------------------
                # STEP 3: OVERALL BENCHMARK RESULTS
                # ----------------------------------------

                if all_times:

                    print("\n" + "=" * 50)
                    print("OVERALL MCP BENCHMARK")
                    print("=" * 50)

                    expected_calls = RUNS * len(tests)

                    print(
                        "MCP health check:",
                        "PASSED"
                    )

                    print(
                        f"Health check latency: "
                        f"{health_time * 1000:.2f} ms"
                    )

                    print(
                        "Expected Databricks tool calls:",
                        expected_calls
                    )

                    print(
                        "Successful Databricks tool calls:",
                        len(all_times)
                    )

                    print(
                        f"Success rate against planned calls: "
                        f"{len(all_times) / expected_calls * 100:.2f}%"
                    )

                    print(
                        f"Average: "
                        f"{statistics.mean(all_times):.3f} sec"
                    )

                    print(
                        f"Average latency: "
                        f"{statistics.mean(all_times) * 1000:.2f} ms"
                    )

                    print(
                        f"Median: "
                        f"{statistics.median(all_times):.3f} sec"
                    )

                    print(
                        f"Minimum: {min(all_times):.3f} sec"
                    )

                    print(
                        f"Maximum: {max(all_times):.3f} sec"
                    )

                    print(
                        "Sub-second calls:",
                        sum(t < 1 for t in all_times),
                        "/",
                        len(all_times)
                    )

                    print("\nBenchmark completed.")

                else:

                    print("\nNo successful benchmark calls.")


if __name__ == "__main__":

    try:

        asyncio.run(benchmark())

    except KeyboardInterrupt:

        print("\nBenchmark stopped by user.")

    except Exception as e:

        print(
            "\nBenchmark error:",
            type(e).__name__
        )

    finally:

        print("\nDiagnostic log location:")
        print(LOG_FILE)

        if LOG_FILE.exists():

            print(
                "Log file size:",
                LOG_FILE.stat().st_size,
                "bytes"
            )

            print(
                "Run 'type mcp_debug.log' "
                "to inspect server messages."
            )
