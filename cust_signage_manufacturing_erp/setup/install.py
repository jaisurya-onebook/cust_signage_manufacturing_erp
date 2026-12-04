import frappe

SIGNAGE_TEMPLATE_NAME = "Onsite Signage Project"
SIGNAGE_PROJECT_TYPE = "Onsite Signage"

SIGNAGE_TASKS = [
	("Site Survey & Measurement", 0.10, 0, 1),
	("Design & Artwork Approval", 0.15, 1, 2),
	("Material Procurement", 0.15, 3, 3),
	("Fabrication & LED Assembly", 0.25, 6, 5),
	("QC & Illumination Test", 0.10, 11, 1),
	("Dispatch & e-Way Bill", 0.10, 12, 1),
	("Onsite Installation & Photos", 0.10, 13, 2),
	("Client Handover & Sign-off", 0.05, 15, 1),
]


def ensure_project_list_fields():
	"""Show Priority in Project list view and ensure Signage Project Type exists."""
	if not frappe.db.exists("Project Type", SIGNAGE_PROJECT_TYPE):
		frappe.get_doc({"doctype": "Project Type", "project_type": SIGNAGE_PROJECT_TYPE}).insert(
			ignore_permissions=True
		)

	from frappe.custom.doctype.property_setter.property_setter import make_property_setter

	make_property_setter("Project", "priority", "in_list_view", 1, "Check")

	# Backfill existing projects missing project_type, priority, or task dates
	from frappe.utils import add_days, today

	schedule_map = {subject: (start, dur) for subject, _, start, dur in SIGNAGE_TASKS}
	for name in frappe.get_all("Project", filters={"project_type": ["is", "not set"]}, pluck="name"):
		frappe.db.set_value("Project", name, "project_type", SIGNAGE_PROJECT_TYPE)
	for name in frappe.get_all("Project", filters={"priority": ["is", "not set"]}, pluck="name"):
		frappe.db.set_value("Project", name, "priority", "Medium")
	for proj in frappe.get_all("Project", fields=["name", "expected_start_date", "creation"]):
		base_date = proj.expected_start_date or proj.creation.date()
		if not proj.expected_start_date:
			frappe.db.set_value("Project", proj.name, "expected_start_date", base_date)
		for task in frappe.get_all(
			"Task",
			filters={"project": proj.name},
			fields=["name", "subject", "status", "exp_start_date", "exp_end_date", "completed_on"],
		):
			if task.subject in schedule_map and (not task.exp_start_date or not task.exp_end_date):
				start_d, dur_d = schedule_map[task.subject]
				frappe.db.set_value(
					"Task",
					task.name,
					{
						"exp_start_date": add_days(base_date, start_d),
						"exp_end_date": add_days(base_date, start_d + dur_d),
					},
				)
			if task.status == "Completed" and not task.completed_on:
				frappe.db.set_value("Task", task.name, "completed_on", today())


def ensure_task_custom_fields():
	"""Add Assigned To field on Task and expose time/assigned fields in list view."""
	from frappe.custom.doctype.custom_field.custom_field import create_custom_fields
	from frappe.custom.doctype.property_setter.property_setter import make_property_setter

	create_custom_fields(
		{
			"Task": [
				{
					"fieldname": "custom_assigned_to",
					"fieldtype": "Link",
					"label": "Assigned To",
					"options": "User",
					"insert_after": "priority",
					"in_list_view": 1,
					"in_standard_filter": 1,
				},
			]
		},
		update=True,
	)
	make_property_setter("Task", "actual_time", "in_list_view", 1, "Check")


def ensure_crm_deal_list_fields():
	"""Show Deal Value, Organization Name, Probability, Closure Date, and Owner in CRM Deal list view."""
	from frappe.custom.doctype.property_setter.property_setter import make_property_setter

	for fieldname in ("organization_name", "deal_value", "probability", "expected_closure_date", "deal_owner", "mobile_no"):
		make_property_setter("CRM Deal", fieldname, "in_list_view", 1, "Check")


def ensure_signage_setup():
	"""Create default Project Template, Tasks, and Project Type for onsite signage."""
	ensure_project_list_fields()
	ensure_task_custom_fields()
	ensure_crm_deal_list_fields()
	if frappe.db.exists("Project Template", SIGNAGE_TEMPLATE_NAME):
		if not frappe.db.get_value("Project Template", SIGNAGE_TEMPLATE_NAME, "project_type"):
			frappe.db.set_value("Project Template", SIGNAGE_TEMPLATE_NAME, "project_type", SIGNAGE_PROJECT_TYPE)
		return

	template_tasks = []
	for subject, weight, start_days, duration_days in SIGNAGE_TASKS:
		existing = frappe.db.get_value(
			"Task", {"subject": subject, "is_template": 1}, "name"
		)
		if existing:
			task_name = existing
			frappe.db.set_value(
				"Task",
				task_name,
				{"start": start_days, "duration": duration_days, "task_weight": weight},
			)
		else:
			task_doc = frappe.get_doc(
				{
					"doctype": "Task",
					"subject": subject,
					"is_template": 1,
					"task_weight": weight,
					"start": start_days,
					"duration": duration_days,
					"status": "Template",
				}
			)
			task_doc.insert(ignore_permissions=True)
			task_name = task_doc.name
		template_tasks.append({"task": task_name, "subject": subject})

	frappe.get_doc(
		{
			"doctype": "Project Template",
			"name": SIGNAGE_TEMPLATE_NAME,
			"project_type": SIGNAGE_PROJECT_TYPE,
			"tasks": template_tasks,
		}
	).insert(ignore_permissions=True)
