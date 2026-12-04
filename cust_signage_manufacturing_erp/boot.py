"""Boot info overrides to keep Signage ERP routing inside the Signage Manufacturing shell."""

import frappe

SIGNAGE_SHELL = "Signage Manufacturing"

SIGNAGE_EXTRA_DOCTYPES = (
	"User",
	"Role",
	"Role Profile",
	"Company",
	"Lead",
	"CRM Deal",
	"Opportunity",
	"Quotation",
	"Sales Order",
	"Signage Site Survey",
	"Signage Artwork Approval",
	"Signage Worker",
	"Project",
	"Task",
	"Project Template",
	"Item",
	"Warehouse",
	"BOM",
	"Production Plan",
	"Material Request",
	"Purchase Order",
	"Purchase Receipt",
	"Purchase Invoice",
	"Work Order",
	"Job Card",
	"Stock Entry",
	"Quality Inspection",
	"Delivery Note",
	"Installation Note",
	"Sales Invoice",
	"Payment Entry",
	"Journal Entry",
	"Account",
	"Customer",
	"Supplier",
	"Contact",
	"Address",
)


def extend_bootinfo(bootinfo):
	"""Pin Signage Manufacturing sidebar entities and supporting ERP doctypes to the Signage shell."""
	module_sidebars = bootinfo.get("module_sidebars") or {}
	if SIGNAGE_SHELL not in module_sidebars:
		return

	bootinfo.home_shell = SIGNAGE_SHELL

	canonical = bootinfo.get("canonical_shell")
	if not isinstance(canonical, dict):
		canonical = {}
		bootinfo.canonical_shell = canonical

	doctype_map = canonical.setdefault("DocType", {})
	report_map = canonical.setdefault("Report", {})
	dashboard_map = canonical.setdefault("Dashboard", {})
	page_map = canonical.setdefault("Page", {})

	kind_maps = {
		"DocType": doctype_map,
		"Report": report_map,
		"Dashboard": dashboard_map,
		"Page": page_map,
	}

	for item in module_sidebars[SIGNAGE_SHELL].get("items") or []:
		link_type = item.get("link_type")
		link_to = item.get("link_to")
		if link_type in kind_maps and link_to:
			kind_maps[link_type][link_to] = SIGNAGE_SHELL

	for dt in frappe.get_all("DocType", filters={"name": ["in", SIGNAGE_EXTRA_DOCTYPES]}, pluck="name"):
		doctype_map[dt] = SIGNAGE_SHELL
