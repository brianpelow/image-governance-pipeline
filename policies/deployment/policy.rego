# Deployment policy: what may reach an environment.
package deployment

import rego.v1

default allow := false

allow if count(deny) == 0

environments := {"dev", "test", "staging", "production"}

deny contains "Unknown environment" if not object.get(input, "environment", "") in environments

deny contains "A registered service ID is required" if object.get(input, "service_id", "") == ""

deny contains "A registered image URL is required" if object.get(input, "image_url", "") == ""

deny contains "Production deployments must reference an image digest" if {
	input.environment == "production"
	not contains(object.get(input, "image_url", ""), "@sha256:")
}
