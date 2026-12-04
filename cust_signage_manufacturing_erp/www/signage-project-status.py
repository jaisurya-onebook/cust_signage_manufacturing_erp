import frappe

no_cache = 1


def get_context(context):
	context.no_breadcrumbs = False
	if frappe.session.user == "Guest":
		frappe.local.flags.redirect_location = "/login?redirect-to=/signage-project-status"
		raise frappe.Redirect

	user = frappe.session.user
	roles = frappe.get_roles(user)
	is_internal = any(r in roles for r in ("System Manager", "Projects Manager", "Projects User", "Sales User"))

	filters = {}
	if not is_internal:
		contact = frappe.db.get_value("Contact", {"user": user}, "name")
		customers = []
		if contact:
			customers = frappe.get_all(
				"Dynamic Link",
				filters={"parent": contact, "parenttype": "Contact", "link_doctype": "Customer"},
				pluck="link_name",
			)
		if customers:
			filters["customer"] = ["in", customers]
		else:
			context.projects = []
			return

	projects = frappe.get_all(
		"Project",
		filters=filters,
		fields=["name", "project_name", "customer", "status", "percent_complete", "expected_end_date"],
		order_by="modified desc",
		limit=50,
	)

	if projects:
		all_tasks = frappe.get_all(
			"Task",
			filters={"project": ["in", [p.name for p in projects]]},
			fields=["name", "project", "subject", "status", "exp_end_date", "progress"],
			order_by="creation asc",
		)
		tasks_by_project = {}
		for t in all_tasks:
			tasks_by_project.setdefault(t.project, []).append(t)
		for p in projects:
			p["tasks"] = tasks_by_project.get(p.name, [])

	context.projects = projects
