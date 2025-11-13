import asyncio
import logging

from app.services.llm_client import DashScopeError, get_dashscope_client


async def main() -> None:
    client = get_dashscope_client()

    messages = [
        {"role": "system", "content": "You are a concise assistant."},
        {"role": "user", "content": "用一句话介绍一下通义千问。"},
    ]

    logging.info("Submitting %d messages to DashScope...", len(messages))
    try:
        reply = await client.generate_chat_completion(messages)
    except DashScopeError as exc:
        logging.error("DashScope call failed: %s", exc)
    else:
        logging.info("DashScope responded successfully.")
        print("=== DashScope reply ===")
        print(reply)


if __name__ == "__main__":
    logging.basicConfig(level=logging.DEBUG, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    asyncio.run(main())


