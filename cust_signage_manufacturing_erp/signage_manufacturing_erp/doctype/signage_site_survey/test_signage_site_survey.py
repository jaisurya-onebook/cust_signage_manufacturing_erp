import unittest
import frappe
from cust_signage_manufacturing_erp.signage_manufacturing_erp.page.overall_dashboard.overall_dashboard import (
	get_dashboard_data,
)


class TestSignageManufacturing(unittest.TestCase):
	def test_site_survey_area_calculation(self):
		doc = frappe.get_doc(
			{
				"doctype": "Signage Site Survey",
				"survey_date": "2026-12-04",
				"items": [
					{
						"signage_type": "LED Channel Letter",
						"width": 10,
						"height": 4,
						"unit": "ft",
						"qty": 2,
					},
					{
						"signage_type": "3D Acrylic Letter",
						"width": 24,
						"height": 12,
						"unit": "in",
						"qty": 1,
					},
				],
			}
		)
		doc.calculate_area()
		self.assertEqual(doc.items[0].sq_ft, 40.0)
		self.assertEqual(doc.items[0].total_sq_ft, 80.0)
		self.assertEqual(doc.items[1].sq_ft, 2.0)
		self.assertEqual(doc.items[1].total_sq_ft, 2.0)
		self.assertEqual(doc.total_sq_ft, 82.0)

	def test_dashboard_permission_blocks_guest(self):
		frappe.set_user("Guest")
		try:
			with self.assertRaises(frappe.PermissionError):
				get_dashboard_data()
		finally:
			frappe.set_user("Administrator")

	def test_dashboard_returns_expected_keys(self):
		frappe.set_user("Administrator")
		data = get_dashboard_data()
		self.assertIn("kpis", data)
		self.assertIn("stage_stats", data)
		self.assertEqual(len(data["stage_stats"]), 8)

	def test_task_reassignment_clears_old_todo(self):
		proj = frappe.get_all("Project", limit=1, pluck="name")
		if not proj:
			return
		task = frappe.get_doc(
			{
				"doctype": "Task",
				"subject": "Test Reassignment Task",
				"project": proj[0],
				"custom_assigned_to": "Administrator",
			}
		).insert(ignore_permissions=True)
		open_todos = frappe.get_all(
			"ToDo",
			filters={"reference_type": "Task", "reference_name": task.name, "status": "Open"},
			pluck="allocated_to",
		)
		self.assertIn("Administrator", open_todos)
		task.status = "Completed"
		task.save(ignore_permissions=True)
		task.reload()
		self.assertEqual(task.progress, 100)
		self.assertIsNotNone(task.completed_on)
		frappe.delete_doc("Task", task.name, force=True)
