# Prerequisite 5: Enable Security Scanning

**Validation**: `security_scanning_enabled` is true on the registration

Run secret scanning and static analysis on every merge request, and container scanning on every image. Set `security_scanning_enabled` when you register the service. The validator refuses to build a service without it.
