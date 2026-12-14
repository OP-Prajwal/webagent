
from langgraph.graph import StateGraph, START, END

from Agentstate import AgentState
from groqconnect import llm


async def planner_node(state: AgentState):

    instruction = state["user_instruction"]

    response = await llm.ainvoke([
        (
            "system",
            """
            You are a web automation task planner.

            Break the user's request into clear,
            sequential and executable steps.

            Return only the steps.
            """
        ),
        ("human", instruction)
    ])

    plan = [
        line.strip()
        for line in response.content.splitlines()
        if line.strip()
    ]

    return {
        "execution_plan": plan,
        "current_step": 0,
        "status": "planned"
    }


# Build graph
builder = StateGraph(AgentState)

builder.add_node("planner", planner_node)

builder.add_edge(START, "planner")
builder.add_edge("planner", END)

agent = builder.compile()


# Run graph
if __name__ == "__main__":
    import asyncio

    async def main():

        result = await agent.ainvoke({
            "user_instruction": (
                "Find a wireless mouse under Rs.1500 "
                "on Amazon and compare three products."
            )
        })

        print("\nExecution Plan:")

        for step in result["execution_plan"]:
            print(step)

    asyncio.run(main())
