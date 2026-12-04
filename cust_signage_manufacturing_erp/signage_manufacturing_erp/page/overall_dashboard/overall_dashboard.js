frappe.pages["overall-dashboard"].on_page_load = function (wrapper) {
	const page = frappe.ui.make_app_page({
		parent: wrapper,
		title: __("Overall Dashboard"),
		single_column: true,
	});

	page.set_primary_action(__("Refresh"), () => load_dashboard(), "refresh");

	const STAGE_LABELS = {
		"Site Survey & Measurement": __("Survey"),
		"Design & Artwork Approval": __("Design"),
		"Material Procurement": __("Material"),
		"Fabrication & LED Assembly": __("Fabrication"),
		"QC & Illumination Test": __("QC"),
		"Dispatch & e-Way Bill": __("Dispatch"),
		"Onsite Installation & Photos": __("Install"),
		"Client Handover & Sign-off": __("Handover"),
	};

	const $main = $(`
		<div class="signage-overall-dashboard p-3">
			<div class="row mb-3" id="signage-kpis-1"></div>
			<div class="row mb-3" id="signage-kpis-2"></div>
			<div class="row mb-3">
				<div class="col-md-6 mb-3">
					<div class="widget dashboard-widget-box h-100">
						<div class="widget-head">
							<div class="widget-label"><div class="widget-title">${__("Onsite Signage Stage Pipeline")}</div></div>
						</div>
						<div class="widget-body"><div id="chart-stage-pipeline"></div></div>
					</div>
				</div>
				<div class="col-md-6 mb-3">
					<div class="widget dashboard-widget-box h-100">
						<div class="widget-head">
							<div class="widget-label"><div class="widget-title">${__("Delayed & Due Projects")}</div></div>
							<div class="widget-control"><a href="/desk/signage-manufacturing/project" class="btn btn-xs btn-default">${__("View All")}</a></div>
						</div>
						<div class="widget-body pt-2"><div id="table-delayed-projects"></div></div>
					</div>
				</div>
			</div>
			<div class="widget dashboard-widget-box mb-3">
				<div class="widget-head">
					<div class="widget-label"><div class="widget-title">${__("Onsite Project Progress")}</div></div>
					<div class="widget-control"><a href="/desk/signage-manufacturing/project-task-board" class="btn btn-xs btn-default">${__("Open Task Board")}</a></div>
				</div>
				<div class="widget-body pt-2" id="signage-project-bars"></div>
			</div>
			<div class="row">
				<div class="col-md-6 mb-3">
					<div class="widget dashboard-widget-box h-100">
						<div class="widget-head">
							<div class="widget-label"><div class="widget-title">${__("Recent Site Surveys")}</div></div>
							<div class="widget-control"><a href="/desk/signage-manufacturing/signage-site-survey" class="btn btn-xs btn-default">${__("View All")}</a></div>
						</div>
						<div class="widget-body pt-2" id="table-surveys"></div>
					</div>
				</div>
				<div class="col-md-6 mb-3">
					<div class="widget dashboard-widget-box h-100">
						<div class="widget-head">
							<div class="widget-label"><div class="widget-title">${__("Recent Sales Orders")}</div></div>
							<div class="widget-control"><a href="/desk/signage-manufacturing/sales-order" class="btn btn-xs btn-default">${__("View All")}</a></div>
						</div>
						<div class="widget-body pt-2" id="table-sales"></div>
					</div>
				</div>
			</div>
		</div>
	`).appendTo(page.main);

	function number_widget(title, value, subtitle, route) {
		return `
			<div class="col-md-3 col-sm-6 mb-2">
				<div class="widget number-widget-box h-100" style="cursor: pointer;" data-route="${route}">
					<div class="widget-head">
						<div class="widget-label">
							<div class="widget-title">${frappe.utils.escape_html(title)}</div>
						</div>
					</div>
					<div class="widget-body">
						<div class="widget-content">
							<div class="number">${value}</div>
							<div class="card-stats grey-stat">
								<span class="percentage-stat-area text-muted small">${frappe.utils.escape_html(subtitle)}</span>
							</div>
						</div>
					</div>
				</div>
			</div>
		`;
	}

	$main.on("click", ".number-widget-box[data-route]", function () {
		frappe.set_route($(this).data("route"));
	});

	function load_dashboard() {
		frappe.call({
			method: "cust_signage_manufacturing_erp.signage_manufacturing_erp.page.overall_dashboard.overall_dashboard.get_dashboard_data",
			callback(r) {
				const d = r.message || {};
				const k = d.kpis || {};

				$("#signage-kpis-1").html(
					[
						number_widget(__("Active Projects"), k.active_projects || 0, __("Onsite Signage Jobs"), "/desk/signage-manufacturing/project"),
						number_widget(__("Open Tasks"), k.open_tasks || 0, __("Across Active Projects"), "/desk/signage-manufacturing/project-task-board"),
						number_widget(__("Sales Orders"), format_currency(k.sales_total || 0), `${__("Billed")}: ${format_currency(k.invoiced_total || 0)}`, "/desk/signage-manufacturing/sales-order"),
						number_widget(__("Total Stock Value"), format_currency(k.stock_value || 0), __("All Warehouses"), "/desk/signage-manufacturing/item"),
					].join("")
				);

				$("#signage-kpis-2").html(
					[
						number_widget(__("Pending Receivables"), format_currency(k.outstanding_receivables || 0), __("Unpaid Sales Invoices"), "/desk/signage-manufacturing/sales-invoice"),
						number_widget(__("Pending Artwork"), k.pending_artwork || 0, __("Awaiting Client Sign-Off"), "/desk/signage-manufacturing/signage-artwork-approval"),
						number_widget(__("Work Orders Done"), k.wo_completed || 0, __("Fabrication Completed"), "/desk/signage-manufacturing/work-order"),
						number_widget(__("Installations Done"), k.installations || 0, __("Site Handovers"), "/desk/signage-manufacturing/installation-note"),
					].join("")
				);

				const stages = d.stage_stats || [];
				$("#chart-stage-pipeline").empty();
				if (stages.length) {
					new frappe.Chart("#chart-stage-pipeline", {
						data: {
							labels: stages.map((s) => STAGE_LABELS[s.stage] || s.stage),
							datasets: [
								{ name: __("Completed"), values: stages.map((s) => s.completed) },
								{ name: __("Open"), values: stages.map((s) => s.open) },
							],
						},
						type: "bar",
						height: 240,
						colors: ["#10B981", "#3B82F6"],
						barOptions: { stacked: true },
					});
				}

				const delayed = d.delayed_projects || [];
				$("#table-delayed-projects").html(
					delayed.length
						? `<table class="table table-sm mb-0"><thead><tr><th>${__("Project")}</th><th>${__("Due Date")}</th><th>${__("Done")}</th><th>${__("Status")}</th></tr></thead><tbody>` +
						delayed
							.map((p) => {
								const due = p.expected_end_date ? frappe.datetime.str_to_user(p.expected_end_date) : "—";
								const pct = Math.round(p.percent_complete || 0);
								const badge = p.is_delayed
									? `<span class="indicator-pill red">${p.days_late > 0 ? `${p.days_late}d ${__("Late")}` : `${p.overdue_tasks} ${__("Overdue")}`}</span>`
									: `<span class="indicator-pill green">${__("On Track")}</span>`;
								return `<tr><td><a href="/desk/signage-manufacturing/project/${encodeURIComponent(p.name)}">${frappe.utils.escape_html(p.name)}</a><div class="small text-muted">${frappe.utils.escape_html(p.customer || "")}</div></td><td>${due}</td><td>${pct}%</td><td>${badge}</td></tr>`;
							})
							.join("") +
						`</tbody></table>`
						: `<div class="text-muted py-4 text-center">${__("No delayed projects")}</div>`
				);

				const projects = d.projects || [];
				if (!projects.length) {
					$("#signage-project-bars").html(`<div class="text-muted">${__("No projects yet.")}</div>`);
				} else {
					$("#signage-project-bars").html(
						projects
							.map((p) => {
								const pct = Math.round(p.percent_complete || 0);
								return `
									<div class="mb-3">
										<div class="d-flex justify-content-between small mb-1">
											<div>
												<a href="/desk/signage-manufacturing/project/${encodeURIComponent(p.name)}" class="font-weight-bold">${frappe.utils.escape_html(p.project_name)}</a>
												<span class="text-muted ml-2">(${frappe.utils.escape_html(p.name)})</span>
											</div>
											<div>
												<span class="text-muted mr-2">${p.done_tasks}/${p.total_tasks} ${__("tasks")}</span>
												<b>${pct}%</b>
											</div>
										</div>
										<div class="progress" style="height: 8px;">
											<div class="progress-bar bg-success" style="width: ${pct}%;"></div>
										</div>
									</div>
								`;
							})
							.join("")
					);
				}

				const surveys = d.surveys || [];
				$("#table-surveys").html(
					surveys.length
						? `<table class="table table-sm mb-0"><thead><tr><th>${__("Survey")}</th><th>${__("Customer")}</th><th>${__("Sq. Ft.")}</th><th>${__("Status")}</th></tr></thead><tbody>` +
						surveys
							.map(
								(s) =>
									`<tr><td><a href="/desk/signage-manufacturing/signage-site-survey/${encodeURIComponent(s.name)}">${frappe.utils.escape_html(s.name)}</a></td><td>${frappe.utils.escape_html(s.customer || "")}</td><td>${flt(s.total_sq_ft, 1)}</td><td><span class="indicator-pill blue">${frappe.utils.escape_html(s.status)}</span></td></tr>`
							)
							.join("") +
						`</tbody></table>`
						: `<div class="text-muted">${__("No surveys yet.")}</div>`
				);

				const orders = d.sales_orders || [];
				$("#table-sales").html(
					orders.length
						? `<table class="table table-sm mb-0"><thead><tr><th>${__("Order")}</th><th>${__("Customer")}</th><th>${__("Amount")}</th><th>${__("Status")}</th></tr></thead><tbody>` +
						orders
							.map(
								(o) =>
									`<tr><td><a href="/desk/signage-manufacturing/sales-order/${encodeURIComponent(o.name)}">${frappe.utils.escape_html(o.name)}</a></td><td>${frappe.utils.escape_html(o.customer || "")}</td><td>${format_currency(o.grand_total)}</td><td><span class="indicator-pill green">${frappe.utils.escape_html(o.status)}</span></td></tr>`
							)
							.join("") +
						`</tbody></table>`
						: `<div class="text-muted">${__("No sales orders yet.")}</div>`
				);
			},
		});
	}

	load_dashboard();
};
