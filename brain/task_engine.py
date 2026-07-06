"""Task Execution Engine - Executes planned tasks autonomously."""

import asyncio
import concurrent.futures
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any

from config.logging_config import logger
from tools.tool_manager import execute as tool_execute


class StepStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass
class ExecutionStep:
    step_id: str
    description: str
    agent: str
    tool: str | None = None
    parameters: dict[str, Any] = field(default_factory=dict)
    status: StepStatus = StepStatus.PENDING
    result: str | None = None
    error: str | None = None
    start_time: datetime | None = None
    end_time: datetime | None = None
    retry_count: int = 0


@dataclass
class TaskExecution:
    task_id: str
    goal: str
    steps: list[ExecutionStep] = field(default_factory=list)
    status: str = "pending"
    created_at: datetime = field(default_factory=datetime.now)
    started_at: datetime | None = None
    completed_at: datetime | None = None
    total_time: float = 0.0
    tools_used: list[str] = field(default_factory=list)
    final_result: str | None = None
    error: str | None = None


class TaskEngine:
    """Autonomous task execution engine that executes planned tasks step by step."""

    def __init__(self, max_retries: int = 3, approval_callback: Callable | None = None, max_parallel: int = 3):
        self.max_retries = max_retries
        self.approval_callback = approval_callback
        self.max_parallel = max_parallel
        self.current_task: TaskExecution | None = None
        self.execution_history: list[TaskExecution] = []
        self.step_callback: Callable | None = None
        self.stream_callback: Callable | None = None
        self._executor = concurrent.futures.ThreadPoolExecutor(max_workers=max_parallel)

    def set_step_callback(self, callback: Callable):
        """Set callback for step execution updates (for live streaming)."""
        self.step_callback = callback

    def set_stream_callback(self, callback: Callable):
        """Set callback for live streaming updates (for GUI)."""
        self.stream_callback = callback

    def _notify_step_update(self, step: ExecutionStep):
        """Notify about step updates."""
        if self.step_callback:
            try:
                self.step_callback(step)
            except Exception as e:
                logger.warning(f"Step callback failed: {e}")

        if self.stream_callback:
            try:
                self.stream_callback({
                    "type": "step_update",
                    "step_id": step.step_id,
                    "description": step.description,
                    "agent": step.agent,
                    "status": step.status.value,
                    "result": step.result,
                    "error": step.error,
                    "timestamp": datetime.now().isoformat()
                })
            except Exception as e:
                logger.warning(f"Stream callback failed: {e}")

    async def execute_plan(self, plan: dict[str, Any]) -> TaskExecution:
        """Execute a complete plan from the planner.

        Args:
            plan: Dictionary with goal, steps, and agents from planner.

        Returns:
            TaskExecution with complete results.
        """
        task = TaskExecution(
            task_id=f"task_{int(time.time())}",
            goal=plan.get("goal", "Unknown goal"),
        )

        steps_data = plan.get("steps", [])
        agents_data = plan.get("agents", [])
        parallel_groups = plan.get("parallel_groups", [])

        # Create execution steps
        for i, step_desc in enumerate(steps_data):
            agent = agents_data[i] if i < len(agents_data) else "manager"
            task.steps.append(ExecutionStep(
                step_id=f"step_{i+1}",
                description=step_desc,
                agent=agent
            ))

        self.current_task = task
        task.status = "running"
        task.started_at = datetime.now()

        logger.info(f"Starting task execution: {task.task_id} - {task.goal}")

        try:
            # Notify task started
            if self.stream_callback:
                try:
                    self.stream_callback({
                        "type": "task_started",
                        "task_id": task.task_id,
                        "goal": task.goal,
                        "timestamp": datetime.now().isoformat()
                    })
                except Exception as e:
                    logger.warning(f"Stream callback failed: {e}")

            # Execute steps, respecting parallel groups
            if parallel_groups:
                await self._execute_parallel_groups(task, parallel_groups)
            else:
                for step in task.steps:
                    success = await self._execute_step(step, task)
                    if not success and step.status == StepStatus.FAILED:
                        if step.retry_count >= self.max_retries:
                            logger.error(f"Step {step.step_id} failed after {self.max_retries} retries")
                            task.status = "failed"
                            task.error = f"Step {step.step_id} failed: {step.error}"
                            break

            if task.status != "failed":
                task.status = "completed"
                task.final_result = self._generate_final_report(task)

        except Exception as e:
            logger.exception(f"Task execution failed: {e}")
            task.status = "failed"
            task.error = str(e)
        finally:
            task.completed_at = datetime.now()
            if task.started_at:
                task.total_time = (task.completed_at - task.started_at).total_seconds()

            self.execution_history.append(task)
            self.current_task = None
            logger.info(f"Task {task.task_id} completed with status: {task.status}")

        return task

    async def _execute_parallel_groups(self, task: TaskExecution, parallel_groups: list[list[int]]):
        """Execute steps in parallel groups.
        
        Args:
            task: The task being executed.
            parallel_groups: List of lists containing step indices that can run in parallel.
        """
        all_step_indices = set(range(len(task.steps)))
        grouped_indices = set()

        for group in parallel_groups:
            grouped_indices.update(group)

            # Execute this group in parallel
            steps_to_run = [task.steps[i] for i in group if i < len(task.steps)]
            if steps_to_run:
                await self._execute_parallel_steps(steps_to_run, task)

        # Execute remaining steps sequentially
        remaining = all_step_indices - grouped_indices
        for i in sorted(remaining):
            if i < len(task.steps):
                success = await self._execute_step(task.steps[i], task)
                if not success and task.steps[i].status == StepStatus.FAILED:
                    if task.steps[i].retry_count >= self.max_retries:
                        logger.error(f"Step {task.steps[i].step_id} failed after {self.max_retries} retries")
                        task.status = "failed"
                        task.error = f"Step {task.steps[i].step_id} failed: {task.steps[i].error}"
                        break

    async def _execute_parallel_steps(self, steps: list[ExecutionStep], task: TaskExecution):
        """Execute multiple steps in parallel."""
        async def run_step(step):
            step.status = StepStatus.RUNNING
            step.start_time = datetime.now()
            self._notify_step_update(step)

            try:
                if self._requires_approval(step):
                    approved = await self._request_approval(step)
                    if not approved:
                        step.status = StepStatus.SKIPPED
                        step.result = "Skipped by user"
                        self._notify_step_update(step)
                        return True

                result = await self._run_step(step)
                step.result = result
                step.status = StepStatus.COMPLETED
                step.end_time = datetime.now()

                if step.tool and step.tool not in task.tools_used:
                    task.tools_used.append(step.tool)

                self._notify_step_update(step)
                return True
            except Exception as e:
                step.error = str(e)
                step.status = StepStatus.FAILED
                step.end_time = datetime.now()
                step.retry_count += 1
                self._notify_step_update(step)

                if step.retry_count < self.max_retries:
                    logger.info(f"Retrying step {step.step_id} (attempt {step.retry_count + 1})")
                    await asyncio.sleep(1)
                    return await run_step(step)
                return False

        # Run all steps in parallel
        await asyncio.gather(*[run_step(step) for step in steps])

    async def _execute_step(self, step: ExecutionStep, task: TaskExecution) -> bool:
        """Execute a single step.

        Args:
            step: The step to execute.
            task: The parent task.

        Returns:
            True if step succeeded, False otherwise.
        """
        step.status = StepStatus.RUNNING
        step.start_time = datetime.now()
        self._notify_step_update(step)

        logger.info(f"Executing step {step.step_id}: {step.description} (agent: {step.agent})")

        try:
            # Check if approval needed
            if self._requires_approval(step):
                approved = await self._request_approval(step)
                if not approved:
                    step.status = StepStatus.SKIPPED
                    step.result = "Skipped by user"
                    self._notify_step_update(step)
                    return True

            # Execute the step
            result = await self._run_step(step)

            step.result = result
            step.status = StepStatus.COMPLETED
            step.end_time = datetime.now()

            # Track tools used
            if step.tool and step.tool not in task.tools_used:
                task.tools_used.append(step.tool)

            self._notify_step_update(step)
            logger.info(f"Step {step.step_id} completed successfully")
            return True

        except Exception as e:
            step.error = str(e)
            step.status = StepStatus.FAILED
            step.end_time = datetime.now()
            step.retry_count += 1

            self._notify_step_update(step)
            logger.error(f"Step {step.step_id} failed: {e}")

            if step.retry_count < self.max_retries:
                logger.info(f"Retrying step {step.step_id} (attempt {step.retry_count + 1})")
                await asyncio.sleep(1)  # Brief delay before retry
                return await self._execute_step(step, task)

            return False

    def _requires_approval(self, step: ExecutionStep) -> bool:
        """Check if step requires user approval."""
        if not self.approval_callback:
            return False

        destructive_tools = [
            "delete_file", "delete_folder", "execute_terminal",
            "rm -rf", "del /f", "format", "shutdown"
        ]
        destructive_agents = ["terminal", "file_manager"]

        return (step.tool in destructive_tools or
                step.agent in destructive_agents)

    async def _request_approval(self, step: ExecutionStep) -> bool:
        """Request user approval for destructive action."""
        if not self.approval_callback:
            return True

        message = f"Approve? {step.agent} will {step.description}"
        return await self.approval_callback(message)

    async def _run_step(self, step: ExecutionStep) -> str:
        """Run the actual step using the appropriate tool/agent."""
        # Map agent to tool execution
        agent_tool_map = {
            "browser": "browser",
            "file_manager": "file_manager",
            "terminal": "terminal",
            "vision": "vision",
            "voice": "voice",
            "coding": "python",
            "research": "web_search",
        }

        tool = agent_tool_map.get(step.agent, "manager")
        step.tool = tool

        # Execute via tool manager
        user_input = step.description
        if tool != "manager":
            # Add tool prefix for explicit routing
            prefixes = {
                "browser": "open",
                "file_manager": "read file",
                "terminal": "run",
                "vision": "screenshot",
                "voice": "speak",
            }
            prefix = prefixes.get(tool, "")
            if prefix:
                user_input = f"{prefix} {user_input}"

        result = tool_execute(user_input)
        return result if result else f"Executed: {step.description}"

    def _generate_final_report(self, task: TaskExecution) -> str:
        """Generate a final execution report."""
        report = [
            f"Task Execution Report: {task.task_id}",
            f"Goal: {task.goal}",
            f"Status: {task.status}",
            f"Total Time: {task.total_time:.2f}s",
            f"Tools Used: {', '.join(task.tools_used) if task.tools_used else 'None'}",
            f"Steps Completed: {sum(1 for s in task.steps if s.status == StepStatus.COMPLETED)}/{len(task.steps)}",
            "",
            "Step Details:"
        ]

        for step in task.steps:
            status_icon = {
                StepStatus.COMPLETED: "✓",
                StepStatus.FAILED: "✗",
                StepStatus.SKIPPED: "⊘",
                StepStatus.RUNNING: "⟳",
                StepStatus.PENDING: "○"
            }.get(step.status, "?")

            duration = ""
            if step.start_time and step.end_time:
                duration = f" ({(step.end_time - step.start_time).total_seconds():.2f}s)"

            report.append(f"  {status_icon} {step.step_id}: {step.description}{duration}")

            if step.result:
                report.append(f"    Result: {step.result[:200]}")
            if step.error:
                report.append(f"    Error: {step.error}")

        return "\n".join(report)

    def get_execution_history(self) -> list[TaskExecution]:
        """Get all completed task executions."""
        return self.execution_history

    def get_task_by_id(self, task_id: str) -> TaskExecution | None:
        """Get a specific task execution by ID."""
        for task in self.execution_history:
            if task.task_id == task_id:
                return task
        return None


# Global task engine instance
task_engine = TaskEngine()


async def execute_task(plan: dict[str, Any], approval_callback: Callable | None = None) -> TaskExecution:
    """Execute a task plan."""
    engine = TaskEngine(approval_callback=approval_callback)
    return await engine.execute_plan(plan)
