import json
import frappe


@frappe.whitelist()
def get_project_tasks(project=None, status=None, assigned_to=None):
	"""Return Projects with their child Tasks grouped below each Project."""
	project_filters = {}
	if project:
		project_filters["name"] = project

	projects = frappe.get_list(
		"Project",
		filters=project_filters,
		fields=[
			"name",
			"project_name",
			"customer",
			"sales_order",
			"status",
			"priority",
			"project_type",
			"percent_complete",
			"expected_start_date",
			"expected_end_date",
		],
		order_by="modified desc",
		limit=50,
	)

	task_filters = {"is_template": 0}
	if project:
		task_filters["project"] = project
	if status:
		task_filters["status"] = status
	if assigned_to:
		task_filters["custom_assigned_to"] = assigned_to

	tasks = frappe.get_list(
		"Task",
		filters=task_filters,
		fields=[
			"name",
			"subject",
			"project",
			"status",
			"priority",
			"custom_assigned_to",
			"_assign",
			"expected_time",
			"actual_time",
			"exp_start_date",
			"exp_end_date",
			"completed_on",
			"progress",
		],
		order_by="exp_start_date asc, creation asc",
		limit=500,
	)

	tasks_by_project = {}
	for t in tasks:
		if not t.get("custom_assigned_to") and t.get("_assign"):
			try:
				assigned_list = json.loads(t._assign)
				if assigned_list:
					t["custom_assigned_to"] = ", ".join(assigned_list)
			except Exception:
				pass
		tasks_by_project.setdefault(t.project, []).append(t)

	result = []
	for p in projects:
		p_tasks = tasks_by_project.get(p.name, [])
		if (status or assigned_to) and not p_tasks:
			continue
		p["tasks"] = p_tasks
		result.append(p)

	return result
