# Privacy, Trust & Accessibility Checklist

This checklist is a security, privacy and UX improvement backlog for SRMS, which stores student records. It is **not a compliance declaration**.

## Privacy and transparency
- [ ] Publish a privacy notice identifying student fields collected, purposes, who can access records, storage, retention, sharing, deletion and a contact route.
- [ ] Document terms of use and administrator/operator responsibilities.
- [ ] Collect only fields necessary for the registration and management workflow.
- [ ] Define retention, correction, export and deletion procedures for student records and database backups.
- [ ] Do not expose student details in public pages, logs, error messages, URLs or demo screenshots.
- [ ] Review third-party packages, hosting, analytics and SDKs for privacy/security implications.
- [ ] If cookies or analytics are introduced, disclose them and obtain appropriate consent for non-essential tracking.
- [ ] If the system is used for minors, assess applicable age/guardian consent and school/organization requirements with the responsible institution.

## Security and honest claims
- [ ] Restrict record viewing, editing and deletion to authenticated, authorized roles before production use.
- [ ] Protect against CSRF, injection, insecure direct object references, weak session handling and unsafe file/database access.
- [ ] Avoid real student data in public demos; use synthetic examples.
- [ ] Do not claim “fully secure,” legally compliant or institution-ready without independent validation.
- [ ] Do not publish fake reviews, testimonials or performance claims.
- [ ] Disclose any actual costs and limitations; avoid hidden fees.
- [ ] Use licensed images, icons, fonts and other assets, keeping attribution/license records.

## Accessibility and usability
- [ ] Add meaningful alt text to informative images and mark decorative images appropriately.
- [ ] Verify text/UI color contrast and do not communicate errors or status through color alone.
- [ ] Ensure keyboard navigation, visible focus, logical tab order, labels and accessible validation messages.
- [ ] Avoid deceptive consent or deletion flows; make user choices understandable.

## Release gate
- [ ] Verify role-based access, record privacy, retention/deletion and accessibility with tests.
- [ ] Review applicable privacy and education-record requirements for the deployment jurisdiction and institution before production use.
- [ ] Revisit this checklist whenever new fields, users, integrations or deployment environments are added.

**Status:** Planning checklist. Items are not verified as implemented.
