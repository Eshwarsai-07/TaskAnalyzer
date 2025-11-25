from datetime import date, datetime
import math
from typing import List, Dict, Any, Tuple, Optional


def parse_due_date(due_date_str: Optional[str]) -> Optional[date]:
    if not due_date_str:
        return None
    for fmt in ("%Y-%m-%d", "%d-%m-%Y"):
        try:
            return datetime.strptime(due_date_str, fmt).date()
        except ValueError:
            continue
    return None


def normalize(value: float, min_val: float, max_val: float) -> float:
    if max_val == min_val:
        return 0.0
    return (value - min_val) / (max_val - min_val)


def compute_urgency_score(due: Optional[date], today: Optional[date] = None) -> float:
    """
    Higher value = more urgent. Past-due tasks get highest urgency.
    """
    if today is None:
        today = date.today()

    if due is None:
        return 0.5  # neutral if no date

    days_diff = (due - today).days

    if days_diff < 0:
        return 1.2  # overdue
    if days_diff == 0:
        return 1.0  # due today
    if days_diff <= 3:
        return 0.9
    if days_diff <= 7:
        return 0.7
    if days_diff <= 14:
        return 0.5
    return 0.3  # far away


def compute_effort_score(hours: Optional[float]) -> float:
    """
    Higher value = more attractive (quick wins). We prefer lower effort.
    """
    if hours is None or hours <= 0:
        return 0.5  # neutral
    return 1.0 / math.log(hours + 2, 10)  # use log base 10


def build_dependency_graph(tasks: List[Dict[str, Any]]) -> Dict[str, List[str]]:
    graph: Dict[str, List[str]] = {}
    for t in tasks:
        task_id = str(t.get("id"))
        deps = [str(d) for d in t.get("dependencies", []) if d is not None]
        graph[task_id] = deps
    return graph


def detect_cycles(graph: Dict[str, List[str]]) -> List[List[str]]:
    """
    Detect circular dependencies using DFS.
    Returns a list of cycles (each cycle is a list of node IDs).
    """
    visited = set()
    stack = set()
    cycles: List[List[str]] = []

    def dfs(node: str, path: List[str]):
        if node in stack:
            if node in path:
                idx = path.index(node)
                cycles.append(path[idx:] + [node])
            return
        if node in visited:
            return

        visited.add(node)
        stack.add(node)
        for neigh in graph.get(node, []):
            dfs(neigh, path + [neigh])
        stack.remove(node)

    for node in graph.keys():
        if node not in visited:
            dfs(node, [node])

    return cycles


def compute_dependency_importance(tasks: List[Dict[str, Any]]) -> Dict[str, int]:
    """
    For each task, count how many other tasks depend on it.
    More dependents => more important to complete early.
    """
    dependents_count: Dict[str, int] = {str(t.get("id")): 0 for t in tasks}
    for t in tasks:
        for dep in t.get("dependencies", []):
            dep_id = str(dep)
            if dep_id in dependents_count:
                dependents_count[dep_id] += 1
    return dependents_count


def get_strategy_weights(strategy: str) -> Dict[str, float]:
    """
    Define weightings for:
    - urgency
    - importance
    - effort
    - dependency
    """
    strategy = (strategy or "smart_balance").lower()
    if strategy == "fastest_wins":
        return {"urgency": 0.2, "importance": 0.2, "effort": 0.6, "dependency": 0.0}
    if strategy == "high_impact":
        return {"urgency": 0.2, "importance": 0.7, "effort": 0.0, "dependency": 0.1}
    if strategy == "deadline_driven":
        return {"urgency": 0.7, "importance": 0.2, "effort": 0.0, "dependency": 0.1}
    # default: Smart Balance
    return {"urgency": 0.35, "importance": 0.35, "effort": 0.15, "dependency": 0.15}


def score_tasks(
    tasks: List[Dict[str, Any]],
    strategy: str = "smart_balance",
) -> Tuple[List[Dict[str, Any]], List[List[str]]]:
    """
    Main scoring function.

    Input: list of task dicts
    Output: (scored_tasks, cycles)

    Each scored task includes:
      - score
      - components (normalized)
      - explanation
      - issues (list of strings)
      - strategy_used
    """
    today = date.today()
    weights = get_strategy_weights(strategy)

    urgency_vals: List[float] = []
    effort_vals: List[float] = []
    importance_vals: List[float] = []
    parsed_dates: Dict[str, Optional[date]] = {}

    dep_importance_map = compute_dependency_importance(tasks)

    for t in tasks:
        t_id = str(t.get("id"))
        due_date = parse_due_date(t.get("due_date"))
        parsed_dates[t_id] = due_date

        urgency_val = compute_urgency_score(due_date, today)
        urgency_vals.append(urgency_val)

        effort_val = compute_effort_score(t.get("estimated_hours"))
        effort_vals.append(effort_val)

        imp_raw = t.get("importance", 5)
        try:
            imp_val = float(imp_raw)
        except (ValueError, TypeError):
            imp_val = 5.0
        importance_vals.append(imp_val)

    urg_min, urg_max = min(urgency_vals), max(urgency_vals)
    eff_min, eff_max = min(effort_vals), max(effort_vals)
    imp_min, imp_max = min(importance_vals), max(importance_vals)

    graph = build_dependency_graph(tasks)
    cycles = detect_cycles(graph)

    dep_values = list(dep_importance_map.values())
    dep_min, dep_max = (min(dep_values), max(dep_values)) if dep_values else (0, 0)

    scored_tasks: List[Dict[str, Any]] = []

    for idx, t in enumerate(tasks):
        t_id = str(t.get("id"))
        issues: List[str] = []

        due_date = parsed_dates[t_id]
        urg = urgency_vals[idx]
        eff = effort_vals[idx]
        imp = importance_vals[idx]
        dep_raw = dep_importance_map.get(t_id, 0)

        urg_n = normalize(urg, urg_min, urg_max)
        eff_n = normalize(eff, eff_min, eff_max)
        imp_n = normalize(imp, imp_min, imp_max)
        dep_n = normalize(dep_raw, dep_min, dep_max) if dep_max > 0 else 0.0

        if t.get("due_date") in (None, ""):
            issues.append("Missing or invalid due_date, treated with neutral urgency.")
        if t.get("estimated_hours") in (None, ""):
            issues.append("Missing estimated_hours, treated with neutral effort.")
        if not isinstance(t.get("importance"), (int, float)):
            issues.append("Invalid importance, defaulted to 5.")

        in_cycle = any(t_id in cycle for cycle in cycles)
        if in_cycle:
            issues.append("Task is part of a circular dependency.")

        score = (
            weights["urgency"] * urg_n
            + weights["importance"] * imp_n
            + weights["effort"] * eff_n
            + weights["dependency"] * dep_n
        )

        explanation_parts: List[str] = []
        if due_date is None:
            explanation_parts.append("No due date, medium urgency assumption.")
        else:
            explanation_parts.append(f"Due on {due_date.isoformat()} (urgency={urg_n:.2f}).")



        explanation_parts.append(
            f"Importance={int(imp)} contributes {weights['importance']:.2f} weight."
        )
        explanation_parts.append(
            f"Effort={t.get('estimated_hours', 'N/A')}h (quick wins preferred)."
        )

        dep_count = dep_importance_map.get(t_id, 0)
        if dep_count > 0:
            explanation_parts.append(f"Blocks {dep_count} dependent task(s)."
            )
        if in_cycle:
            explanation_parts.append("In a dependency cycle; handle carefully.")

        explanation = " ".join(explanation_parts)

        scored = {
            **t,
            "score": round(score, 4),
            "components": {
                "urgency": round(urg_n, 3),
                "importance": round(imp_n, 3),
                "effort": round(eff_n, 3),
                "dependency": round(dep_n, 3),
            },
            "strategy_used": strategy,
            "explanation": explanation,
            "issues": issues,
        }
        scored_tasks.append(scored)

    scored_tasks.sort(key=lambda x: x["score"], reverse=True)
    return scored_tasks, cycles
