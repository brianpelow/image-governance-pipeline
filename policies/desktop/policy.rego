# Desktop image policy: patches, software versions and required agents.
package desktop

import rego.v1

default allow := false

allow if count(deny) == 0

deny contains msg if {
	some patch in object.get(input, "required_patches", [])
	not patch in object.get(input, "applied_patches", [])
	msg := sprintf("Required patch %s is missing", [patch])
}

deny contains msg if {
	some software in object.get(input, "software_manifest", [])
	approved := input.approved_software[software.name]
	version := object.get(software, "version", "(no version)")
	minimum := object.get(approved, "min_version", "(no minimum set)")
	not at_least(version, minimum)
	msg := sprintf("%s %s is below the minimum %s", [software.name, version, minimum])
}

deny contains msg if {
	some software in object.get(input, "software_manifest", [])
	name := object.get(software, "name", "(unnamed)")
	not input.approved_software[name]
	msg := sprintf("%s is not approved software", [name])
}

deny contains "The corporate root CA certificate is not installed" if {
	not object.get(input, "corporate_root_ca_installed", false)
}

deny contains "The endpoint security agent is not installed" if {
	not object.get(input, "endpoint_security_installed", false)
}

# An unparsable version is not at least anything, so it is denied.
at_least(version, minimum) if {
	semver.is_valid(version)
	semver.is_valid(minimum)
	semver.compare(version, minimum) >= 0
}
