import frappe
from cust_signage_manufacturing_erp.setup.install import SIGNAGE_PROJECT_TYPE, SIGNAGE_TEMPLATE_NAME


def on_task_update(doc, method=None):
	"""Sync custom_assigned_to with Frappe ToDo assignment and set completed_on."""
	if doc.get("custom_assigned_to"):
		from frappe.desk.form import assign_to

		stale_todos = frappe.get_all(
			"ToDo",
			filters={
				"reference_type": "Task",
				"reference_name": doc.name,
				"allocated_to": ["!=", doc.custom_assigned_to],
				"status": "Open",
			},
			pluck="allocated_to",
		)
		for old_user in stale_todos:
			assign_to.remove("Task", doc.name, old_user)

		existing = frappe.get_all(
			"ToDo",
			filters={
				"reference_type": "Task",
				"reference_name": doc.name,
				"allocated_to": doc.custom_assigned_to,
				"status": "Open",
			},
			limit=1,
		)
		if not existing:
			assign_to.add(
				{
					"assign_to": [doc.custom_assigned_to],
					"doctype": "Task",
					"name": doc.name,
					"description": doc.subject,
				}
			)

	if doc.status == "Completed":
		if not doc.completed_on:
			doc.db_set("completed_on", frappe.utils.today())
		if doc.progress != 100:
			doc.db_set("progress", 100)


def _complete_project_task(project, subject_keyword):
	if not project:
		return
	tasks = frappe.get_all(
		"Task",
		filters={
			"project": project,
			"subject": ["like", f"%{subject_keyword}%"],
			"status": ["!=", "Completed"],
		},
		pluck="name",
	)
	for task_name in tasks:
		task = frappe.get_doc("Task", task_name)
		task.status = "Completed"
		task.progress = 100
		if not task.completed_on:
			task.completed_on = frappe.utils.today()
		task.save(ignore_permissions=True)


def on_sales_order_submit(doc, method=None):
	"""Auto-create an Onsite Signage Project when a Sales Order is submitted."""
	if doc.project:
		return

	if not frappe.db.exists("Project Template", SIGNAGE_TEMPLATE_NAME):
		return

	project_name = f"{doc.customer_name or doc.customer} - {doc.name}"
	if frappe.db.exists("Project", project_name):
		doc.db_set("project", project_name)
		return

	project = frappe.get_doc(
		{
			"doctype": "Project",
			"project_name": project_name,
			"project_template": SIGNAGE_TEMPLATE_NAME,
			"project_type": SIGNAGE_PROJECT_TYPE,
			"priority": "Medium",
			"customer": doc.customer,
			"sales_order": doc.name,
			"expected_start_date": doc.transaction_date or frappe.utils.today(),
			"expected_end_date": doc.delivery_date,
			"company": doc.company,
			"estimated_costing": round(float(doc.grand_total or 0) * 0.7, 2),
			"percent_complete_method": "Task Weight",
		}
	)
	project.insert(ignore_permissions=True)
	doc.db_set("project", project.name)

	_ensure_project_budget(project.name, doc.company, project.estimated_costing)

	# Link any related Site Survey or Artwork Approval to the newly created Project
	quotations = {d.prevdoc_docname for d in doc.items if d.prevdoc_docname}
	for qtn in quotations:
		for dt in ("Signage Site Survey", "Signage Artwork Approval"):
			names = frappe.get_all(dt, filters={"quotation": qtn, "project": ["is", "not set"]}, pluck="name")
			for name in names:
				frappe.db.set_value(dt, name, "project", project.name)
				if dt == "Signage Site Survey":
					status = frappe.db.get_value(dt, name, "status")
					if status in ("Survey Completed", "Approved"):
						_complete_project_task(project.name, "Site Survey & Measurement")


def _ensure_project_budget(project_name, company, amount):
	"""Create a submitted Project Budget if Fiscal Year and Expense account exist."""
	if not amount or amount <= 0:
		return
	if frappe.db.exists("Budget", {"project": project_name, "docstatus": ["!=", 2]}):
		return
	fy = frappe.db.get_value(
		"Fiscal Year",
		{"year_start_date": ["<=", frappe.utils.today()], "year_end_date": [">=", frappe.utils.today()]},
		["name", "year_start_date", "year_end_date"],
		as_dict=True,
	)
	abbr = frappe.db.get_value("Company", company, "abbr")
	account = f"Cost of Goods Sold - {abbr}" if abbr else None
	if not (fy and account and frappe.db.exists("Account", account)):
		return
	budget = frappe.get_doc(
		{
			"doctype": "Budget",
			"budget_against": "Project",
			"project": project_name,
			"company": company,
			"from_fiscal_year": fy.name,
			"to_fiscal_year": fy.name,
			"budget_start_date": fy.year_start_date,
			"budget_end_date": fy.year_end_date,
			"account": account,
			"budget_amount": amount,
			"action_if_annual_budget_exceeded": "Warn",
			"action_if_accumulated_monthly_budget_exceeded": "Warn",
		}
	)
	budget.insert(ignore_permissions=True)
	budget.submit()


def on_work_order_update(doc, method=None):
	"""Mark Fabrication & LED Assembly completed when Work Order completes."""
	if doc.status == "Completed" and doc.project:
		_complete_project_task(doc.project, "Fabrication & LED Assembly")


def on_stock_entry_submit(doc, method=None):
	"""Mark Fabrication & LED Assembly completed when Manufacture Stock Entry completes Work Order."""
	if doc.stock_entry_type == "Manufacture" and doc.work_order:
		wo_status, wo_project = frappe.db.get_value("Work Order", doc.work_order, ["status", "project"])
		project = doc.project or wo_project
		if wo_status == "Completed" and project:
			_complete_project_task(project, "Fabrication & LED Assembly")


def on_delivery_note_submit(doc, method=None):
	"""Mark Dispatch & e-Way Bill completed when Delivery Note is submitted."""
	if doc.project:
		_complete_project_task(doc.project, "Dispatch & e-Way Bill")


def on_installation_note_submit(doc, method=None):
	"""Mark Onsite Installation & Client Handover completed when Installation Note is submitted."""
	project = doc.get("project")
	if not project:
		for item in doc.get("items") or []:
			if item.get("prevdoc_doctype") == "Delivery Note" and item.get("prevdoc_docname"):
				project = frappe.db.get_value("Delivery Note", item.prevdoc_docname, "project")
				if project:
					break
	if project:
		_complete_project_task(project, "Onsite Installation")
		_complete_project_task(project, "Client Handover")
