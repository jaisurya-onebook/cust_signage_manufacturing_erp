import frappe
from frappe.model.document import Document


class SignageWorker(Document):
	pass


@frappe.whitelist()
def get_worker_tasks(user=None):
	"""Return all Tasks assigned to this worker's ERP User."""
	if not user:
		return []
	frappe.has_permission("Task", "read", throw=True)
	return frappe.get_list(
		"Task",
		filters={"is_template": 0, "custom_assigned_to": user},
		fields=[
			"name",
			"subject",
			"project",
			"status",
			"priority",
			"actual_time",
			"expected_time",
			"exp_end_date",
			"progress",
		],
		order_by="exp_end_date asc, modified desc",
		limit=100,
	)
