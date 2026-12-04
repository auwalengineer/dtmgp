from dtmgp.setup.security import _ensure_employee_property_setters


def execute():
	# Re-apply the Employee bank_name options so existing sites get "Providus Unity Bank".
	_ensure_employee_property_setters()
