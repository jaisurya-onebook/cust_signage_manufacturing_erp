import frappe
from frappe.model.document import Document
from frappe.utils import now_datetime
from cust_signage_manufacturing_erp.services.flow import _complete_project_task


class SignageArtworkApproval(Document):
	def validate(self):
		if self.status == "Approved" and not self.client_approved_on:
			self.client_approved_on = now_datetime()

	def on_update(self):
		if self.status == "Approved" and self.project:
			_complete_project_task(self.project, "Design & Artwork Approval")
