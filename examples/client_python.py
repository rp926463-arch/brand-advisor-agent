"""CLI streaming client for the Brand Advisor Agent."""

import asyncio
import json
import sys

import httpx

AGENT_URL = "http://localhost:8081/v1/stream"


async def chat(message: str, thread_id: str | None = None) -> str | None:
    payload = {"message": message, "user_id": "roshan"}
    if thread_id:
        payload["thread_id"] = thread_id

    returned_thread_id = None

    async with httpx.AsyncClient(timeout=120.0) as client:
        async with client.stream("POST", AGENT_URL, json=payload) as resp:
            resp.raise_for_status()
            async for line in resp.aiter_lines():
                if not line.startswith("data: "):
                    continue
                raw = line[6:]
                if raw == "[DONE]":
                    print()
                    break
                data = json.loads(raw)

                if data["type"] == "token":
                    print(data["content"], end="", flush=True)
                    returned_thread_id = data.get("thread_id", returned_thread_id)
                elif data["type"] == "message":
                    content = data.get("content", {})
                    if content.get("type") == "tool_call":
                        print(f"\n  [calling {content['name']}...]", flush=True)
                    elif content.get("type") == "tool_result":
                        print(f"  [got result from {content['name']}]", flush=True)
                    returned_thread_id = data.get("thread_id", returned_thread_id)
                elif data["type"] == "error":
                    print(f"\n[ERROR] {data['content']}", file=sys.stderr)

    return returned_thread_id


async def main() -> None:
    print("Brand Advisor Agent — CLI Client")
    print("Type 'quit' to exit.\n")

    thread_id = None
    while True:
        try:
            message = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            break

        if not message or message.lower() in ("quit", "exit"):
            break

        print("Advisor: ", end="", flush=True)
        thread_id = await chat(message, thread_id)
        print()


if __name__ == "__main__":
    asyncio.run(main())
