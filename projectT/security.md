# Security, Privacy, and Ethics

- Authentication: JWT (HS256), bcrypt password hashing
- Authorization: role-based (admin)
- Rate limiting: default 100/hour per IP (tune as needed)
- CORS: restricted in production
- Storage: evidence via S3-compatible storage (MinIO/AWS S3)
- Privacy: No public exposure of reports or identities; access is internal only
	- Reporter contact is never stored in raw form when provided; it is hashed with a secret pepper.
	- Anonymous submissions discard contact information entirely.
- Logging/Audit: Admin actions should be logged (AuditLog model included)
- Legal: Follow university privacy policy and applicable laws; prohibit defamatory content and spam
- Data retention: Define retention and deletion policies for reports and evidence
- PII minimization: Reporter contact optional; default to anonymity
