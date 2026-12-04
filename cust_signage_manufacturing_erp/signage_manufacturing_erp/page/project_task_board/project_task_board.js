frappe.pages["project-task-board"].on_page_load = function (wrapper) {
	const page = frappe.ui.make_app_page({
		parent: wrapper,
		title: __("Tasks by Project"),
		single_column: true,
	});

	const state = { project: null, status: null, assigned_to: null };

	page.add_field({
		fieldname: "project",
		label: __("Project"),
		fieldtype: "Link",
		options: "Project",
		change() {
			state.project = this.get_value();
			load_board();
		},
	});

	page.add_field({
		fieldname: "status",
		label: __("Task Status"),
		fieldtype: "Select",
		options: "\nOpen\nWorking\nPending Review\nOverdue\nCompleted\nCancelled",
		change() {
			state.status = this.get_value();
			load_board();
		},
	});

	page.add_field({
		fieldname: "assigned_to",
		label: __("Assigned To"),
		fieldtype: "Link",
		options: "User",
		change() {
			state.assigned_to = this.get_value();
			load_board();
		},
	});

	page.set_primary_action(__("New Task"), () => frappe.new_doc("Task"), "add");
	page.set_secondary_action(__("Refresh"), () => load_board(), "refresh");

	const $container = $('<div class="signage-project-board p-3"></div>').appendTo(page.main);

	$container.on("click", ".project-card-header", function (e) {
		if ($(e.target).closest("a").length) return;
		const $card = $(this).closest(".widget");
		const $body = $card.find(".project-tasks-body");
		const $chevron = $card.find(".project-chevron");
		$body.slideToggle(150);
		$chevron.text($chevron.text() === "▸" ? "▾" : "▸");
	});

	function status_badge(status) {
		const map = {
			Completed: "green",
			Working: "orange",
			Open: "blue",
			Overdue: "red",
			"Pending Review": "yellow",
			Cancelled: "gray",
		};
		const color = map[status] || "gray";
		return `<span class="indicator-pill ${color}">${frappe.utils.escape_html(status || "")}</span>`;
	}

	function format_date_only(val) {
		if (!val) return "—";
		return frappe.datetime.str_to_user(String(val).split(" ")[0]);
	}

	function load_board() {
		$container.html(`<div class="text-muted py-4">${__("Loading projects and tasks...")}</div>`);
		frappe.call({
			method: "cust_signage_manufacturing_erp.signage_manufacturing_erp.page.project_task_board.project_task_board.get_project_tasks",
			args: state,
			callback(r) {
				const projects = r.message || [];
				if (!projects.length) {
					$container.html(`<div class="text-muted py-4">${__("No matching projects or tasks found.")}</div>`);
					return;
				}
				const autoExpand = Boolean(state.project || state.status || state.assigned_to);
				const html = projects
					.map((p) => {
						const pct = Math.round(p.percent_complete || 0);
						const tasks = p.tasks || [];
						const doneCount = tasks.filter((t) => t.status === "Completed").length;
						const nextTask = tasks.find((t) => t.status !== "Completed");
						const startStr = format_date_only(p.expected_start_date);
						const endStr = format_date_only(p.expected_end_date);
						const rows = tasks
							.map((t) => {
								const est = flt(t.expected_time || 0);
								const act = flt(t.actual_time || 0);
								const timeText = act || est ? `${act}h / ${est}h` : "—";
								const due = format_date_only(t.exp_end_date);
								const assigned = t.custom_assigned_to
									? frappe.utils.escape_html(t.custom_assigned_to)
									: `<span class="text-muted">${__("Unassigned")}</span>`;
								return `
									<tr>
										<td><a href="/desk/signage-manufacturing/task/${encodeURIComponent(t.name)}">${frappe.utils.escape_html(t.subject)}</a></td>
										<td>${status_badge(t.status)}</td>
										<td>${frappe.utils.escape_html(t.priority || "—")}</td>
										<td>${assigned}</td>
										<td>${timeText}</td>
										<td>${due}</td>
									</tr>
								`;
							})
							.join("");

						return `
							<div class="widget dashboard-widget-box mb-3" style="padding: 18px 22px;">
								<div class="project-card-header" style="cursor: pointer;">
									<div class="d-flex justify-content-between align-items-center">
										<div class="d-flex align-items-center" style="min-width: 0;">
											<span class="project-chevron mr-2 text-muted" style="font-size: 13px; width: 14px;">${autoExpand ? "▾" : "▸"}</span>
											<a href="/desk/signage-manufacturing/project/${encodeURIComponent(p.name)}" class="font-weight-bold text-dark" style="font-size: 15px;">${frappe.utils.escape_html(p.project_name)}</a>
											<span class="badge badge-light ml-2 text-muted">${frappe.utils.escape_html(p.name)}</span>
										</div>
										<div class="d-flex align-items-center flex-shrink-0 ml-3">
											<span class="small font-weight-bold mr-3">${pct}%</span>
											${status_badge(p.status)}
										</div>
									</div>
									<div class="row mt-3 mb-2 small" style="padding-left: 22px;">
										<div class="col-md-3 col-sm-6 mb-1">
											<span class="text-muted">${__("Customer")}:</span>
											<div class="font-weight-medium">${frappe.utils.escape_html(p.customer || "—")}</div>
										</div>
										<div class="col-md-3 col-sm-6 mb-1">
											<span class="text-muted">${__("Sales Order / Type")}:</span>
											<div>${p.sales_order ? `<a href="/desk/signage-manufacturing/sales-order/${encodeURIComponent(p.sales_order)}">${frappe.utils.escape_html(p.sales_order)}</a>` : "—"} · ${frappe.utils.escape_html(p.project_type || "—")}</div>
										</div>
										<div class="col-md-3 col-sm-6 mb-1">
											<span class="text-muted">${__("Timeline / Priority")}:</span>
											<div>${startStr} → ${endStr} · <b>${frappe.utils.escape_html(p.priority || "Medium")}</b></div>
										</div>
										<div class="col-md-3 col-sm-6 mb-1">
											<span class="text-muted">${__("Tasks")} (${doneCount}/${tasks.length}):</span>
											<div>${nextTask ? `${__("Next")}: ${frappe.utils.escape_html(nextTask.subject)}` : `<span class="text-success">${__("All tasks completed")}</span>`}</div>
										</div>
									</div>
									<div class="progress mt-2" style="height: 8px; margin-left: 22px; margin-bottom: 0;">
										<div class="progress-bar bg-success" style="width: ${pct}%;"></div>
									</div>
								</div>
								<div class="project-tasks-body mt-3 pt-3 border-top" style="display: ${autoExpand ? "block" : "none"};">
									<div class="table-responsive">
										<table class="table table-bordered table-sm mb-0">
											<thead class="thead-light">
												<tr>
													<th>${__("Task")}</th>
													<th>${__("Status")}</th>
													<th>${__("Priority")}</th>
													<th>${__("Assigned To")}</th>
													<th>${__("Time (Taken / Est)")}</th>
													<th>${__("Due Date")}</th>
												</tr>
											</thead>
											<tbody>
												${rows || `<tr><td colspan="6" class="text-muted text-center">${__("No tasks")}</td></tr>`}
											</tbody>
										</table>
									</div>
								</div>
							</div>
						`;
					})
					.join("");
				$container.html(html);
			},
		});
	}

	load_board();
};
