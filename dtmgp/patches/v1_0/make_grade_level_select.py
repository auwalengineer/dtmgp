import frappe

from dtmgp.setup.security import EMPLOYEE_GRADE_FIELD, GRADE_LEVELS, _ensure_employee_fields
from dtmgp.workforce import grade_label


def execute():
	"""Grade Level becomes a Select (Level 1-15, Con 1-12). Rewrite legacy free-text values
	such as "GL 08" to "Level 8" first so existing records stay valid; values that don't map
	to the scale are left untouched for HR to correct (they still show in the edit form)."""
	if frappe.db.has_column("Employee", EMPLOYEE_GRADE_FIELD):
		values = frappe.db.sql_list(
			f"select distinct `{EMPLOYEE_GRADE_FIELD}` from `tabEmployee` where ifnull(`{EMPLOYEE_GRADE_FIELD}`, '') != ''"
		)
		for value in values:
			_rewrite("Employee", EMPLOYEE_GRADE_FIELD, value)
		# Draft promotion reviews apply their proposed grade to the Employee on submit.
		drafts = frappe.get_all("Employee Promotion", filters={"docstatus": 0}, pluck="name")
		if drafts:
			rows = frappe.get_all(
				"Employee Property History",
				filters={"parenttype": "Employee Promotion", "parent": ["in", drafts], "fieldname": EMPLOYEE_GRADE_FIELD},
				fields=["name", "current", "new"],
			)
			for row in rows:
				updates = {key: _mapped(row[key]) for key in ("current", "new") if _mapped(row[key]) != row[key]}
				if updates:
					frappe.db.set_value("Employee Property History", row.name, updates, update_modified=False)
	_ensure_employee_fields()


def _mapped(value):
	label = grade_label(value)
	return label if label in GRADE_LEVELS else value


def _rewrite(doctype, field, value):
	new = _mapped(value)
	if new != value:
		frappe.db.sql(f"update `tab{doctype}` set `{field}` = %s where `{field}` = %s", (new, value))
