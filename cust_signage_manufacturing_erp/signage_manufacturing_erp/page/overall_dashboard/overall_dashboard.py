import frappe
from frappe.utils import flt


@frappe.whitelist()
def get_dashboard_data():
	"""Return KPIs, stage pipeline, warehouse stock, project progress, and recent activity."""
	frappe.only_for(
		("System Manager", "Projects Manager", "Projects User", "Sales User", "Manufacturing User", "Accounts User")
	)
	active_projects = frappe.db.count("Project", {"status": "Open"})
	open_tasks = frappe.db.count("Task", {"is_template": 0, "status": ["in", ["Open", "Working", "Overdue", "Pending Review"]]})
	sales_total = flt(
		frappe.db.sql("SELECT COALESCE(SUM(grand_total), 0) FROM `tabSales Order` WHERE docstatus = 1")[0][0]
	)
	invoiced_total = flt(
		frappe.db.sql("SELECT COALESCE(SUM(grand_total), 0) FROM `tabSales Invoice` WHERE docstatus = 1")[0][0]
	)
	stock_value = flt(
		frappe.db.sql("SELECT COALESCE(SUM(stock_value), 0) FROM `tabBin`")[0][0]
	)
	outstanding_receivables = flt(
		frappe.db.sql("SELECT COALESCE(SUM(outstanding_amount), 0) FROM `tabSales Invoice` WHERE docstatus = 1")[0][0]
	)
	pending_artwork = frappe.db.count(
		"Signage Artwork Approval", {"status": ["in", ["Pending Design", "Sent to Client", "Revision Requested"]]}
	)
	wo_completed = frappe.db.count("Work Order", {"docstatus": 1, "status": "Completed"})
	installations = frappe.db.count("Installation Note", {"docstatus": 1})

	# Stage pipeline across all project tasks (single grouped query)
	stages = [
		"Site Survey & Measurement",
		"Design & Artwork Approval",
		"Material Procurement",
		"Fabrication & LED Assembly",
		"QC & Illumination Test",
		"Dispatch & e-Way Bill",
		"Onsite Installation & Photos",
		"Client Handover & Sign-off",
	]
	stage_rows = frappe.db.sql(
		"""
		SELECT subject, status, COUNT(*) AS cnt
		FROM `tabTask`
		WHERE is_template = 0 AND subject IN %s
		GROUP BY subject, status
		""",
		(stages,),
		as_dict=True,
	)
	stage_counts = {}
	for row in stage_rows:
		bucket = stage_counts.setdefault(row.subject, {"completed": 0, "open": 0})
		if row.status == "Completed":
			bucket["completed"] += row.cnt
		else:
			bucket["open"] += row.cnt

	stage_stats = [
		{
			"stage": s,
			"completed": stage_counts.get(s, {}).get("completed", 0),
			"open": stage_counts.get(s, {}).get("open", 0),
		}
		for s in stages
	]

	# Delayed / due projects (past expected_end_date or with overdue tasks)
	today_str = frappe.utils.today()
	overdue_task_rows = frappe.db.sql(
		"""
		SELECT project, COUNT(*) AS overdue_cnt
		FROM `tabTask`
		WHERE is_template = 0 AND status != 'Completed' AND exp_end_date < %s
		GROUP BY project
		""",
		(today_str,),
		as_dict=True,
	)
	overdue_map = {r.project: r.overdue_cnt for r in overdue_task_rows}

	open_projects = frappe.get_all(
		"Project",
		filters={"status": "Open"},
		fields=["name", "project_name", "customer", "percent_complete", "expected_end_date"],
		order_by="expected_end_date asc",
		limit=6,
	)
	delayed_projects = []
	for p in open_projects:
		days_late = frappe.utils.date_diff(today_str, p.expected_end_date) if p.expected_end_date else 0
		overdue_tasks = overdue_map.get(p.name, 0)
		p["days_late"] = max(days_late, 0)
		p["overdue_tasks"] = overdue_tasks
		p["is_delayed"] = days_late > 0 or overdue_tasks > 0
		delayed_projects.append(p)
	delayed_projects.sort(key=lambda x: (not x["is_delayed"], -x["days_late"], -x["overdue_tasks"]))

	# Project progress bars (single grouped task query)
	projects = frappe.get_all(
		"Project",
		fields=["name", "project_name", "customer", "status", "priority", "percent_complete", "expected_end_date"],
		order_by="modified desc",
		limit=6,
	)
	if projects:
		proj_names = [p.name for p in projects]
		proj_task_rows = frappe.db.sql(
			"""
			SELECT project, status, COUNT(*) AS cnt
			FROM `tabTask`
			WHERE project IN %s
			GROUP BY project, status
			""",
			(proj_names,),
			as_dict=True,
		)
		proj_counts = {}
		for row in proj_task_rows:
			bucket = proj_counts.setdefault(row.project, {"total": 0, "done": 0})
			bucket["total"] += row.cnt
			if row.status == "Completed":
				bucket["done"] += row.cnt
		for p in projects:
			counts = proj_counts.get(p.name, {})
			p["total_tasks"] = counts.get("total", 0)
			p["done_tasks"] = counts.get("done", 0)

	# Recent surveys
	surveys = frappe.get_all(
		"Signage Site Survey",
		fields=["name", "customer", "status", "total_sq_ft", "survey_date"],
		order_by="modified desc",
		limit=5,
	)

	# Recent sales orders
	sales_orders = frappe.get_all(
		"Sales Order",
		filters={"docstatus": 1},
		fields=["name", "customer", "grand_total", "status", "project"],
		order_by="modified desc",
		limit=5,
	)

	return {
		"kpis": {
			"active_projects": active_projects,
			"open_tasks": open_tasks,
			"sales_total": sales_total,
			"invoiced_total": invoiced_total,
			"stock_value": stock_value,
			"outstanding_receivables": outstanding_receivables,
			"pending_artwork": pending_artwork,
			"wo_completed": wo_completed,
			"installations": installations,
		},
		"stage_stats": stage_stats,
		"delayed_projects": delayed_projects,
		"projects": projects,
		"surveys": surveys,
		"sales_orders": sales_orders,
	}
