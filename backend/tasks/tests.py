from datetime import date, timedelta
from django.test import TestCase
from .scoring import score_tasks


class ScoringAlgorithmTests(TestCase):
    def test_high_importance_prioritized_in_high_impact(self):
        today = date.today().isoformat()
        tasks = [
            {
                "id": "1",
                "title": "Low importance",
                "due_date": today,
                "estimated_hours": 2,
                "importance": 2,
                "dependencies": [],
            },
            {
                "id": "2",
                "title": "High importance",
                "due_date": today,
                "estimated_hours": 2,
                "importance": 9,
                "dependencies": [],
            },
        ]
        scored, _ = score_tasks(tasks, strategy="high_impact")
        self.assertEqual(scored[0]["title"], "High importance")


    def test_overdue_task_more_urgent_in_deadline_driven(self):
        overdue = (date.today() - timedelta(days=1)).isoformat()
        later = (date.today() + timedelta(days=5)).isoformat()

        tasks = [
            {
                "id": "1",
                "title": "Overdue",
                "due_date": overdue,
                "estimated_hours": 2,
                "importance": 5,
                "dependencies": [],
            },
            {
                "id": "2",
                "title": "Later",
                "due_date": later,
                "estimated_hours": 2,
                "importance": 5,
                "dependencies": [],
            },
        ]
        scored, _ = score_tasks(tasks, strategy="deadline_driven")
        self.assertEqual(scored[0]["title"], "Overdue")


    def test_circular_dependencies_detected(self):
        today = date.today().isoformat()
        tasks = [
            {
                "id": "A",
                "title": "Task A",
                "due_date": today,
                "estimated_hours": 1,
                "importance": 5,
                "dependencies": ["B"],
            },
            {
                "id": "B",
                "title": "Task B",
                "due_date": today,
                "estimated_hours": 1,
                "importance": 5,
                "dependencies": ["A"],
            },
        ]
        scored, cycles = score_tasks(tasks, strategy="smart_balance")
        self.assertTrue(len(cycles) > 0)
        for t in scored:
            self.assertTrue(
                any("circular dependency" in msg.lower() for msg in t["issues"])
            )
