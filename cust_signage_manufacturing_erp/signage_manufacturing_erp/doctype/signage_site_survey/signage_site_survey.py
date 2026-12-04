import frappe
from frappe.model.document import Document
from frappe.utils import flt

UNIT_TO_FEET = {
	"ft": 1.0,
	"in": 1.0 / 12.0,
	"cm": 1.0 / 30.48,
	"mm": 1.0 / 304.8,
}


class SignageSiteSurvey(Document):
	def validate(self):
		self.calculate_area()

	def calculate_area(self):
		total = 0.0
		for row in self.items:
			factor = UNIT_TO_FEET.get(row.unit or "ft", 1.0)
			width_ft = flt(row.width) * factor
			height_ft = flt(row.height) * factor
			row.sq_ft = flt(width_ft * height_ft, 2)
			row.total_sq_ft = flt(row.sq_ft * (row.qty or 1), 2)
			total += row.total_sq_ft
		self.total_sq_ft = flt(total, 2)


@frappe.whitelist()
def make_artwork_approval(source_name, target_doc=None):
	survey = frappe.get_doc("Signage Site Survey", source_name)
	if not survey.customer:
		frappe.throw("Please select a Customer on the Site Survey before creating Artwork Approval.")

	doc = frappe.new_doc("Signage Artwork Approval")
	doc.customer = survey.customer
	doc.signage_site_survey = survey.name
	doc.quotation = survey.quotation
	doc.project = survey.project
	return doc
