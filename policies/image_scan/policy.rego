# Scan policy: what an image may contain before it is registered.
package image_scan

import rego.v1

default allow := false

allow if count(deny) == 0

max_high_cves := 5

# Missing results are a denial. A scan that did not run is not a clean scan.
deny contains "Vulnerability scan results are missing" if {
	not is_number(input.vulnerability_scan.critical_cves)
}

deny contains "Vulnerability scan results are missing" if {
	not is_number(input.vulnerability_scan.high_cves)
}

deny contains "Secret scan results are missing" if {
	not is_boolean(input.secret_scan.secrets_found)
}

deny contains msg if {
	input.vulnerability_scan.critical_cves > 0
	msg := sprintf("%d critical CVE(s) detected", [input.vulnerability_scan.critical_cves])
}

deny contains msg if {
	input.vulnerability_scan.high_cves > max_high_cves
	msg := sprintf("%d high CVEs detected (maximum %d)", [input.vulnerability_scan.high_cves, max_high_cves])
}

deny contains "Secrets detected in source" if input.secret_scan.secrets_found == true
