#!/usr/bin/env python3
"""
Dev runner: start frontend and backend in parallel for local development.

Usage:
  python dev_run.py
"""
import asyncio
import sys
from asyncio.subprocess import PIPE


async def stream_reader(stream, prefix: str):
    while True:
        line = await stream.readline()
        if not line:
            break
        print(f"[{prefix}] {line.decode().rstrip()}" )


async def main():
    # Start frontend: npm run dev in frontend/
    print("Starting frontend (npm run dev in frontend/)...")
    frontend = await asyncio.create_subprocess_exec(
        "npm", "run", "dev",
        cwd="frontend",
        stdout=PIPE,
        stderr=PIPE,
    )
    # Start backend: uvicorn backend.main:app --reload
    print("Starting backend (uvicorn backend.main:app --reload)...")
    backend = await asyncio.create_subprocess_exec(
        "uvicorn", "backend.main:app", "--reload",
        cwd=".",
        stdout=PIPE,
        stderr=PIPE,
    )

    # Read streams concurrently
    await asyncio.gather(
        stream_reader(frontend.stdout, "frontend"),
        stream_reader(frontend.stderr, "frontend-err"),
        stream_reader(backend.stdout, "backend"),
        stream_reader(backend.stderr, "backend-err"),
    )

    # If one process exits, terminate the other
    if frontend.returncode is not None:
        pass
    if backend.returncode is not None:
        pass

    # Wait for both to finish gracefully
    await frontend.wait()
    await backend.wait()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        sys.exit(0)
