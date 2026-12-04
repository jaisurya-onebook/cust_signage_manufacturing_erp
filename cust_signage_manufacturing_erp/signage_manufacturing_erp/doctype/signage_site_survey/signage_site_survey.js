const UNIT_TO_FEET = {
	ft: 1.0,
	in: 1.0 / 12.0,
	cm: 1.0 / 30.48,
	mm: 1.0 / 304.8,
};

function compute_row_area(frm, cdt, cdn) {
	const row = locals[cdt][cdn];
	const factor = UNIT_TO_FEET[row.unit || "ft"] || 1.0;
	const sq_ft = flt(row.width) * factor * flt(row.height) * factor;
	frappe.model.set_value(cdt, cdn, "sq_ft", flt(sq_ft, 2));
	frappe.model.set_value(cdt, cdn, "total_sq_ft", flt(sq_ft * (row.qty || 1), 2));

	let total = 0;
	(frm.doc.items || []).forEach((d) => {
		total += flt(d.total_sq_ft);
	});
	frm.set_value("total_sq_ft", flt(total, 2));
}

frappe.ui.form.on("Signage Site Survey", {
	refresh(frm) {
		if (!frm.is_new() && frm.doc.customer) {
			frm.add_custom_button(
				__("Create Artwork Approval"),
				() => {
					frappe.model.open_mapped_doc({
						method: "cust_signage_manufacturing_erp.signage_manufacturing_erp.doctype.signage_site_survey.signage_site_survey.make_artwork_approval",
						frm: frm,
					});
				},
				__("Create")
			);
		}
	},
});

frappe.ui.form.on("Signage Survey Item", {
	width: compute_row_area,
	height: compute_row_area,
	unit: compute_row_area,
	qty: compute_row_area,
});
