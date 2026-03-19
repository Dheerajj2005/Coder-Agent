from dotenv import load_dotenv
from langchain_core.globals import set_verbose, set_debug
from langchain_groq.chat_models import ChatGroq
from langgraph.constants import END
from langgraph.graph import StateGraph
from langgraph.prebuilt import create_react_agent
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.output_parsers.json import JsonOutputParser 

try:
    from .prompts import *
    from .states import *
    from .tools import write_file, read_file, get_current_directory, list_files, run_tests
except Exception:
    from agent.prompts import *
    from agent.states import *
    from agent.tools import write_file, read_file, get_current_directory, list_files, run_tests

_ = load_dotenv()

llm = ChatGroq(model="llama-3.3-70b-versatile")


def planner_agent(state: dict) -> dict:
    """Converts user prompt into a structured Plan."""
    user_prompt = state["user_prompt"]
    resp = llm.with_structured_output(Plan).invoke(
        planner_prompt(user_prompt)
    )
    if resp is None:
        raise ValueError("Planner did not return a valid response.")
    return {"plan": resp}


def architect_agent(state: dict) -> dict:
    """Creates TaskPlan from Plan."""
    plan: Plan = state["plan"]
    
    resp = llm.with_structured_output(TaskPlan).invoke(
        architect_prompt(plan=plan.model_dump_json())
    )
    
    if resp is None:
        raise ValueError("Architect did not return a valid response.")

    resp.plan = plan
    print(resp.model_dump_json())
    return {"task_plan": resp}


def coder_agent(state: dict) -> dict:
    """LangGraph tool-using coder agent."""
    coder_state: CoderState = state.get("coder_state")
    if coder_state is None:
        coder_state = CoderState(task_plan=state["task_plan"], current_step_idx=0)
    
    error_report = coder_state.last_error_report
    
    if error_report:
        current_task_info = "The previous task failed tests. You must fix the issue."
        user_prompt_context = f"**CRITICAL BUG FIX REQUIRED:**\n{error_report}\n\nReview the relevant files and use write_file(path, content) to implement the necessary correction."
        coder_state.last_error_report = None
    else:
        steps = coder_state.task_plan.implementation_steps
        if coder_state.current_step_idx >= len(steps):
            return {"coder_state": coder_state, "status": "DONE"}
    
        current_task = steps[coder_state.current_step_idx]
        existing_content = read_file.run(current_task.filepath)

        current_task_info = f"Task: {current_task.task_description}\nFile: {current_task.filepath}"
        user_prompt_context = (
            f"Existing content of {current_task.filepath}:\n{existing_content}\n"
            "Use write_file(path, content) to save your changes."
        )
        
    system_prompt = coder_system_prompt()
    
    user_prompt = (
        f"{current_task_info}\n\n"
        f"{user_prompt_context}"
    )

    coder_tools = [read_file, write_file, list_files, get_current_directory]
    react_agent = create_react_agent(llm, coder_tools)

    react_agent.invoke({"messages": [{"role": "system", "content": system_prompt},
                                     {"role": "user", "content": user_prompt}]})

    if not error_report:
        coder_state.current_step_idx += 1
        
    return {"coder_state": coder_state, "status": "TESTING"} 

def tester_agent(state: dict) -> dict:
    """Runs tests/build and validates project correcctness."""
    plan: Plan = state.get("plan")
    language = plan.techstack if plan else "python"

    code, stdout, stderr = run_tests.run(language)
    logs = stdout + "\n" + stderr

    resp = llm.with_structured_output(TestResult).invoke(tester_prompt(logs))

    if resp is None:
        raise ValueError("Tester agent did not return a valid response.")

    coder_state: CoderState = state["coder_state"]
    
    if not resp.passed and resp.error_summary_for_coder:
        coder_state.last_error_report = resp.error_summary_for_coder
    
    if not resp.passed and coder_state.current_step_idx >= len(coder_state.task_plan.implementation_steps):
         return {"test_results": resp, "tests_passed": resp.passed, "coder_state": coder_state, "status": "FAILURE"}

    if resp.passed and coder_state.current_step_idx >= len(coder_state.task_plan.implementation_steps):
        return {"test_results": resp, "tests_passed": resp.passed, "coder_state": coder_state, "status": "DONE"}

    return {"test_results": resp, "tests_passed": resp.passed, "coder_state": coder_state, "status": "IN_PROGRESS"}


def review_agent(state: dict) -> dict:
    """Review and polishes project after tests pass"""
    files = list_files.run(".")
    sample_contents = ""
    if files and "No files found" not in files:
        first_file = files.split("\n")[0]
        sample_contents = read_file.run(first_file)

    resp = llm.with_structured_output(ReviewFeedback).invoke(
        review_prompt(files, sample_contents)
    )

    if resp is None:
        raise ValueError("Review agent did not return a valid response.")

    if resp.docs_added:
        plan = state.get('plan')
        if plan:
            write_file.run("README.md", f"# {plan.name}\n\n{plan.description}\n")

    return {"review_feedback": resp}
    

graph = StateGraph(dict)

graph.add_node("planner", planner_agent)
graph.add_node("architect", architect_agent)
graph.add_node("coder", coder_agent)
graph.add_node("tester", tester_agent)
graph.add_node("review", review_agent)


graph.add_edge("planner", "architect")
graph.add_edge("architect", "coder")

graph.add_edge("coder", "tester")

graph.add_conditional_edges(
    "tester",
    lambda s: s.get("status"), 
    {
        "DONE": "review", 
        "IN_PROGRESS": "coder", 
        "FAILURE": END
    }
)

graph.add_edge("review", END)

graph.set_entry_point("planner")
agent = graph.compile()

if __name__ == "__main__":
    result = agent.invoke({"user_prompt": "Build a colourful modern todo app in html css and js"},
                          {"recursion_limit": 100})
    print("Final State:", result)