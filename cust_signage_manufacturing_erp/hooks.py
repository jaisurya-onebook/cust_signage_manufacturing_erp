app_name = "cust_signage_manufacturing_erp"
app_title = "Signage ERP"
app_publisher = "Signage Manufacturing"
app_description = "Custom ERP app for Signage Manufacturing and Onsite Project Tracking"
app_email = "info@signageerp.local"
app_license = "mit"
app_logo_url = "/assets/cust_signage_manufacturing_erp/images/signage-erp-logo.svg"
app_home = "/desk/signage-manufacturing/overall-dashboard"

# Apps
# ------------------

required_apps = ["erpnext", "india_compliance"]

after_install = "cust_signage_manufacturing_erp.setup.install.ensure_signage_setup"
after_migrate = "cust_signage_manufacturing_erp.setup.install.ensure_signage_setup"
extend_bootinfo = "cust_signage_manufacturing_erp.boot.extend_bootinfo"

doc_events = {
	"Sales Order": {
		"on_submit": "cust_signage_manufacturing_erp.services.flow.on_sales_order_submit",
	},
	"Work Order": {
		"on_update": "cust_signage_manufacturing_erp.services.flow.on_work_order_update",
	},
	"Stock Entry": {
		"on_submit": "cust_signage_manufacturing_erp.services.flow.on_stock_entry_submit",
	},
	"Delivery Note": {
		"on_submit": "cust_signage_manufacturing_erp.services.flow.on_delivery_note_submit",
	},
	"Installation Note": {
		"on_submit": "cust_signage_manufacturing_erp.services.flow.on_installation_note_submit",
	},
	"Task": {
		"on_update": "cust_signage_manufacturing_erp.services.flow.on_task_update",
	},
}

portal_menu_items = [
	{
		"title": "Signage Project Status",
		"route": "/signage-project-status",
		"reference_doctype": "Project",
		"role": "Customer",
	}
]

# Each item in the list will be shown as an app in the apps page
add_to_apps_screen = [
	{
		"name": "cust_signage_manufacturing_erp",
		"logo": app_logo_url,
		"title": "Signage ERP",
		"route": app_home,
		"sequence_id": 2,
	}
]

# The dock, the rail down the left of the desk, is a document rather than a hook. Author it in
# Manage Dock on a developer-mode site and press Export to App, and it is written to
# `cust_signage_manufacturing_erp/dock/cust_signage_manufacturing_erp/cust_signage_manufacturing_erp.json` for git to carry. An app that ships none has no
# rail: its sidebar gets a switcher in the header instead.
#
# A companion app, one that extends a host app rather than standing on its own, says so with
# `mount_on` on that same record, and its entries are appended to the host's rail. Mounting keeps
# the companion off the apps screen, so it takes precedence over any add_to_apps_screen above.

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/cust_signage_manufacturing_erp/css/cust_signage_manufacturing_erp.css"
# app_include_js = "/assets/cust_signage_manufacturing_erp/js/cust_signage_manufacturing_erp.js"

# include js, css files in header of web template
# web_include_css = "/assets/cust_signage_manufacturing_erp/css/cust_signage_manufacturing_erp.css"
# web_include_js = "/assets/cust_signage_manufacturing_erp/js/cust_signage_manufacturing_erp.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "cust_signage_manufacturing_erp/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_kanban_js = {"doctype" : "public/js/doctype_kanban.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "cust_signage_manufacturing_erp/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# automatically load and sync documents of this doctype from downstream apps
# importable_doctypes = [doctype_1]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "cust_signage_manufacturing_erp.utils.jinja_methods",
# 	"filters": "cust_signage_manufacturing_erp.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "cust_signage_manufacturing_erp.install.before_install"
# after_install = "cust_signage_manufacturing_erp.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "cust_signage_manufacturing_erp.uninstall.before_uninstall"
# after_uninstall = "cust_signage_manufacturing_erp.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "cust_signage_manufacturing_erp.utils.before_app_install"
# after_app_install = "cust_signage_manufacturing_erp.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "cust_signage_manufacturing_erp.utils.before_app_uninstall"
# after_app_uninstall = "cust_signage_manufacturing_erp.utils.after_app_uninstall"

# Build
# ------------------
# To hook into the build process

# after_build = "cust_signage_manufacturing_erp.build.after_build"

# To hook into the build process of other apps
# The list of apps being built is passed as an argument

# after_app_build = "cust_signage_manufacturing_erp.build.after_app_build"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "cust_signage_manufacturing_erp.notifications.get_notification_config"

# Awesome Bar
# -----------
# Extra search results: list of dicts with label, description, route, index.
# route: ["List", "ToDo"], "/desk/docs/some/page", or "https://example.com"
# awesomebar_search = ["cust_signage_manufacturing_erp.search.awesomebar_results"]

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
# 	"*": {
# 		"on_update": "method",
# 		"on_cancel": "method",
# 		"on_trash": "method"
# 	}
# }

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"cust_signage_manufacturing_erp.tasks.all"
# 	],
# 	"daily": [
# 		"cust_signage_manufacturing_erp.tasks.daily"
# 	],
# 	"hourly": [
# 		"cust_signage_manufacturing_erp.tasks.hourly"
# 	],
# 	"weekly": [
# 		"cust_signage_manufacturing_erp.tasks.weekly"
# 	],
# 	"monthly": [
# 		"cust_signage_manufacturing_erp.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "cust_signage_manufacturing_erp.install.before_tests"

# Extend DocType Class
# ------------------------------
#
# Specify custom mixins to extend the standard doctype controller.
# extend_doctype_class = {
# 	"Task": "cust_signage_manufacturing_erp.custom.task.CustomTaskMixin"
# }

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "cust_signage_manufacturing_erp.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "cust_signage_manufacturing_erp.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["cust_signage_manufacturing_erp.utils.before_request"]
# after_request = ["cust_signage_manufacturing_erp.utils.after_request"]

# Job Events
# ----------
# before_job = ["cust_signage_manufacturing_erp.utils.before_job"]
# after_job = ["cust_signage_manufacturing_erp.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"cust_signage_manufacturing_erp.auth.validate"
# ]

# on_social_login = "cust_signage_manufacturing_erp.auth.on_social_login"

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# Translation
# ------------
# List of apps whose translatable strings should be excluded from this app's translations.
# ignore_translatable_strings_from = []

