package policies_test

import rego.v1

import data.deployment
import data.desktop
import data.image_build
import data.image_scan

build(dockerfile) := {"service_id": "SVC-1", "dockerfile": dockerfile}

test_build_allows_pinned_golden_image if {
	image_build.allow with input as build("FROM registry.example.com/golden-rhel-9:v2 AS b\nFROM b\n")
}

test_build_denies_latest if {
	not image_build.allow with input as build("FROM golden-rhel-9:latest\n")
}

test_build_denies_missing_tag if {
	not image_build.allow with input as build("FROM golden-rhel-9\n")
}

test_build_denies_unapproved_later_stage if {
	not image_build.allow with input as build("FROM golden-rhel-9:v2 AS b\nFROM node:22\nCOPY --from=b / /\n")
}

test_build_denies_registry_port_trick if {
	not image_build.allow with input as build("FROM evil.example.com:5000/node\n")
}

test_build_denies_stage_name_used_before_definition if {
	not image_build.allow with input as build("FROM node\nFROM golden-rhel-9:v2 AS node\n")
}

test_build_denies_empty_input if {
	not image_build.allow with input as {}
}

test_scan_allows_clean if {
	image_scan.allow with input as {
		"vulnerability_scan": {"critical_cves": 0, "high_cves": 5},
		"secret_scan": {"secrets_found": false},
	}
}

test_scan_denies_missing_results if {
	not image_scan.allow with input as {}
}

test_scan_denies_partial_results if {
	not image_scan.allow with input as {"vulnerability_scan": {"critical_cves": 0, "high_cves": 0}}
	not image_scan.allow with input as {
		"vulnerability_scan": {"critical_cves": 0},
		"secret_scan": {"secrets_found": false},
	}
}

test_scan_denies_critical if {
	not image_scan.allow with input as {
		"vulnerability_scan": {"critical_cves": 1, "high_cves": 0},
		"secret_scan": {"secrets_found": false},
	}
}

test_deployment_needs_digest_in_production if {
	not deployment.allow with input as {"environment": "production", "service_id": "S", "image_url": "r/a:v1"}
	deployment.allow with input as {"environment": "production", "service_id": "S", "image_url": "r/a@sha256:ab"}
}

test_deployment_denies_unknown_environment if {
	not deployment.allow with input as {"environment": "prod2", "service_id": "S", "image_url": "r/a@sha256:ab"}
}

desktop_ok := {
	"corporate_root_ca_installed": true,
	"endpoint_security_installed": true,
	"required_patches": ["KB1"],
	"applied_patches": ["KB1"],
	"approved_software": {"browser": {"min_version": "9.0.0"}},
	"software_manifest": [{"name": "browser", "version": "10.0.0"}],
}

test_desktop_compares_versions_as_numbers if {
	desktop.allow with input as desktop_ok
}

test_desktop_denies_missing_patch if {
	not desktop.allow with input as object.union(desktop_ok, {"applied_patches": []})
}

test_desktop_denies_empty_input if {
	not desktop.allow with input as {}
}

test_desktop_denies_software_without_a_version if {
	not desktop.allow with input as object.union(desktop_ok, {"software_manifest": [{"name": "browser"}]})
}

test_desktop_denies_unapproved_and_unnamed_software if {
	not desktop.allow with input as object.union(desktop_ok, {"software_manifest": [{"name": "x", "version": "1.0.0"}]})
	not desktop.allow with input as object.union(desktop_ok, {"software_manifest": [{"version": "1.0.0"}]})
}
