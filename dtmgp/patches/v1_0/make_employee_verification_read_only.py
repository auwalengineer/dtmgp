from dtmgp.setup.security import _ensure_employee_fields


def execute():
	# Re-sync the Employee custom fields: Verification Status is now read-only on Desk
	# (set only through a reviewed verification record with the fingerprint captured).
	_ensure_employee_fields()
