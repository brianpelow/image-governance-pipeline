# Build policy: approved, pinned base images for a registered service.
package image_build

import rego.v1

default allow := false

allow if count(deny) == 0

approved_base_images := {
	"golden-ubuntu-24.04",
	"golden-ubuntu-22.04",
	"golden-rhel-9",
	"golden-debian-12",
}

deny contains "Service ID is required: register the service before building" if {
	object.get(input, "service_id", "") == ""
}

deny contains "Dockerfile has no FROM instruction" if count(from_lines) == 0

deny contains msg if {
	some image in external_images
	not base_name(image) in approved_base_images
	msg := sprintf("Base image '%s' is not in the approved list", [image])
}

deny contains msg if {
	some image in external_images
	not is_pinned(image)
	msg := sprintf("Base image '%s' must use a pinned tag or digest", [image])
}

# Each FROM line as words, with flags such as --platform removed.
from_lines := [words |
	some line in split(object.get(input, "dockerfile", ""), "\n")
	all_words := [w | some w in split(trim_space(line), " "); w != ""]
	count(all_words) > 1
	upper(all_words[0]) == "FROM"
	words := [w | some w in array.slice(all_words, 1, count(all_words)); not startswith(w, "--")]
]

# Images pulled from a registry. A stage name is local only after it is defined.
external_images contains words[0] if {
	some i, words in from_lines
	not is_earlier_stage(words[0], i)
}

is_earlier_stage(name, i) if {
	some j, words in from_lines
	j < i
	lower(words[1]) == "as"
	words[2] == name
}

last_segment(image) := segment if {
	parts := split(split(image, "@")[0], "/")
	segment := parts[count(parts) - 1]
}

base_name(image) := split(last_segment(image), ":")[0]

is_pinned(image) if contains(image, "@sha256:")

is_pinned(image) if {
	tag := split(last_segment(image), ":")[1]
	not tag in {"", "latest"}
}
