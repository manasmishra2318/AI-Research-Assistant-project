"""
Agentic AI Research Assistant - Main Entry Point
Run: python main.py
"""

import asyncio
from agents.orchestrator import OrchestratorAgent

async def main():
    print("=" * 60)
    print("  🤖 Agentic AI Research Assistant")
    print("=" * 60)
    print("\nThis system uses multiple AI agents to autonomously:")
    print("  • Break down your research topic into subtasks")
    print("  • Assign subtasks to specialized agents")
    print("  • Synthesize findings into a comprehensive report\n")

    orchestrator = OrchestratorAgent()

    while True:
        topic = input("📝 Enter research topic (or 'quit' to exit): ").strip()
        if topic.lower() in ("quit", "exit", "q"):
            print("\n👋 Goodbye!\n")
            break
        if not topic:
            print("⚠️  Please enter a topic.\n")
            continue

        print(f"\n🚀 Starting agentic research on: '{topic}'\n")
        report = await orchestrator.run(topic)
        print("\n" + "=" * 60)
        print(report)
        print("=" * 60 + "\n")

        # Save report
        filename = f"reports/{topic[:40].replace(' ', '_').lower()}_report.md"
        import os
        os.makedirs("reports", exist_ok=True)
        with open(filename, "w") as f:
            f.write(report)
        print(f"✅ Report saved to: {filename}\n")

if __name__ == "__main__":
    asyncio.run(main())
