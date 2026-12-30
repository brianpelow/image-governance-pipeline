# Prerequisite 3: Map Service Dependencies

**Validation**: Manual in this reference

List each service yours calls and each that calls it, and mark each one hard (yours fails without it) or soft (yours degrades). The `ServiceDependency` model defines the fields. The registry does not store dependencies yet, so onboarding always shows this step as open.
