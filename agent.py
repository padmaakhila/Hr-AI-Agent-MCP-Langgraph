"""
AGENT - LangGraph + Qwen (via Ollama) + MCP client.

Flow:
  user question -> Qwen decides which tool -> MCP client -> MCP server
  -> tool result -> Qwen -> final answer

Run:  python agent.py
"""
import asyncio
import sys
from pathlib import Path

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_ollama import ChatOllama

try:                                    # newer LangChain / LangGraph (v1+)
    from langchain.agents import create_agent as build_agent
except ImportError:                     # older LangGraph
    from langgraph.prebuilt import create_react_agent as build_agent

MODEL = "qwen2.5:7b"          # any Ollama model with tool support (qwen2.5:3b, qwen3:8b, llama3.1:8b ...)
SERVER = str(Path(__file__).parent / "server.py")

SYSTEM_PROMPT = """You are an HR assistant for a company. Use the tools to answer:
- find_employee / list_employees_by_department : employee data (SQLite database)
- read_policy : company policies (leave, work from home, reimbursement, conduct)
- web_search : public information from the internet, only when the answer is not
  in the company data.
Always call a tool when the question needs data. Never invent employee details.
If a tool finds nothing, say so. Keep answers short and clear."""


async def main():
    # 1) MCP client -> starts mcp_server.py as a subprocess (stdio)
    client = MultiServerMCPClient(
        {
            "employee": {
                "command": sys.executable,
                "args": [SERVER],
                "transport": "stdio",
            }
        }
    )
    tools = await client.get_tools()
    print("Connected to MCP server. Tools:", [t.name for t in tools])

    # 2) Qwen running locally in Ollama
    llm = ChatOllama(model=MODEL, temperature=0)

    # 3) LangGraph agent: LLM <-> tools loop
    agent = build_agent(llm, tools)

    history = [SystemMessage(content=SYSTEM_PROMPT)]
    print("\nAsk a question (type 'exit' to quit).")
    print("Examples: Find employee Ravi | Who is in HR? | What is the leave policy? | Latest Python version?\n")

    while True:
        question = input("You: ").strip()
        if question.lower() in {"exit", "quit", "q"}:
            break
        if not question:
            continue

        history.append(HumanMessage(content=question))
        result = await agent.ainvoke({"messages": history})
        messages = result["messages"]

        # show which tools Qwen chose (new messages only)
        for m in messages[len(history):]:
            if getattr(m, "tool_calls", None):
                for tc in m.tool_calls:
                    print(f"  [tool call] {tc['name']}({tc['args']})")

        history = messages  # keep conversation memory
        print(f"\nAssistant: {messages[-1].content}\n")


if __name__ == "__main__":
    asyncio.run(main())