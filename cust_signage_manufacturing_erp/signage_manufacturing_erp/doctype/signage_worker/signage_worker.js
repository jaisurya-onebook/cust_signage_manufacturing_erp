frappe.ui.form.on("Signage Worker", {
	refresh(frm) {
		const $wrapper = frm.fields_dict.assigned_tasks_html.$wrapper;
		if (frm.is_new() || !frm.doc.user) {
			$wrapper.html(
				`<div class="text-muted small py-2">${__(
					"Link an ERP User to view tasks assigned to this worker."
				)}</div>`
			);
			return;
		}

		$wrapper.html(`<div class="text-muted small py-2">${__("Loading assigned tasks...")}</div>`);
		frappe.call({
			method: "cust_signage_manufacturing_erp.signage_manufacturing_erp.doctype.signage_worker.signage_worker.get_worker_tasks",
			args: { user: frm.doc.user },
			callback(r) {
				const tasks = r.message || [];
				if (!tasks.length) {
					$wrapper.html(
						`<div class="text-muted small py-2">${__("No tasks currently assigned to this worker.")}</div>`
					);
					return;
				}
				const rows = tasks
					.map((t) => {
						const due = t.exp_end_date ? frappe.datetime.str_to_user(t.exp_end_date) : "—";
						const timeText = t.actual_time || t.expected_time ? `${flt(t.actual_time)}h / ${flt(t.expected_time)}h` : "—";
						const color = t.status === "Completed" ? "green" : t.status === "Working" ? "orange" : "blue";
						return `
							<tr>
								<td><a href="/desk/signage-manufacturing/task/${encodeURIComponent(t.name)}">${frappe.utils.escape_html(t.subject)}</a></td>
								<td><a href="/desk/signage-manufacturing/project/${encodeURIComponent(t.project || "")}">${frappe.utils.escape_html(t.project || "—")}</a></td>
								<td><span class="indicator-pill ${color}">${frappe.utils.escape_html(t.status)}</span></td>
								<td>${frappe.utils.escape_html(t.priority || "—")}</td>
								<td>${Math.round(t.progress || 0)}%</td>
								<td>${timeText}</td>
								<td>${due}</td>
							</tr>
						`;
					})
					.join("");

				$wrapper.html(`
					<div class="table-responsive">
						<table class="table table-bordered table-sm mb-0">
							<thead>
								<tr>
									<th>${__("Task")}</th>
									<th>${__("Project")}</th>
									<th>${__("Status")}</th>
									<th>${__("Priority")}</th>
									<th>${__("Progress")}</th>
									<th>${__("Time")}</th>
									<th>${__("Due Date")}</th>
								</tr>
							</thead>
							<tbody>${rows}</tbody>
						</table>
					</div>
				`);
			},
		});
	},
});
