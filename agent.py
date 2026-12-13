"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State for the agent graph."""
    conversation: list[types.Content]
    tools: list[dict]
    asker_id: str
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    steps: list[dict]
    tool_results: list[dict]
    reply: str
    session: ClientSession  # Need to pass session through state for tool calls


async def model_step(state: AgentState) -> AgentState:
    """Call the model with the current conversation and available tools."""
    # Check if we've hit the limit
    if state["ai_calls"] >= MAX_AI_CALLS:
        return state
    
    # Call the model
    result = await call_model(state["conversation"], state["tools"])
    
    # Append model's response to conversation
    state["conversation"].append(result["content"])
    
    # Update counters
    state["ai_calls"] += 1
    state["input_tokens"] += result["usage_metadata"]["input_tokens"]
    state["output_tokens"] += result["usage_metadata"]["output_tokens"]
    state["total_tokens"] += result["usage_metadata"]["total_tokens"]
    
    # Add step
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    # Store reply if model provided text
    if result["text"]:
        state["reply"] = result["text"]
    
    return state


async def tool_step(state: AgentState) -> AgentState:
    """Call all requested tools and add results to conversation."""
    # Get the last message (model's response with tool calls)
    last_message = state["conversation"][-1]
    tool_calls = [part.function_call for part in last_message.parts if part.function_call]
    
    calls_and_results = []
    
    # Call each tool
    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(state["session"], call.name, dict(call.args), state["asker_id"])
            # Only add to tool_results if successful (not an exception)
            state["tool_results"].append({"name": call.name, "data": result})
        except Exception as e:
            result = e
        
        seconds = round(time.time() - start, 2)
        calls_and_results.append((call, result))
        state["steps"].append(make_tool_step(call.name, result, seconds))
    
    # Add tool results to conversation
    state["conversation"].append(tool_reply(calls_and_results))
    
    return state


def should_continue(state: AgentState) -> str:
    """Decide whether to call tools or end."""
    # Get the last message
    last_message = state["conversation"][-1]
    
    # Check if it has tool calls
    if last_message.parts:
        for part in last_message.parts:
            if part.function_call:
                return "tools"
    
    return END


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Get available tools
    tools = await list_tools(session)
    
    # Initialize state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "tools": tools,
        "asker_id": asker_id,
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "steps": [],
        "tool_results": [],
        "reply": "",
        "session": session,
    }
    
    # Build the graph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("model", model_step)
    graph.add_node("tools", tool_step)
    
    # Set entry point
    graph.set_entry_point("model")
    
    # Add edges
    graph.add_conditional_edges(
        "model",
        should_continue,
        {
            "tools": "tools",
            END: END,
        }
    )
    graph.add_edge("tools", "model")
    
    # Compile and run
    app = graph.compile()
    result = await app.ainvoke(initial_state)
    
    # Extract and return results
    return {
        "reply": result["reply"],
        "steps": result["steps"],
        "ai_calls": result["ai_calls"],
        "input_tokens": result["input_tokens"],
        "output_tokens": result["output_tokens"],
        "total_tokens": result["total_tokens"],
        "tool_results": result["tool_results"],
    }
