# Organization, users, security and licenses

Page citations refer to the manual identified in [VORTEX operations](../SKILL.md).

## Account and organization

- Use Chrome or Edge on desktop. Camera and service connectivity require internet access. An invited operator joins through the email link and signs in. A service owner creating an organization uses **Create account > Verify Email > Sign in**, enters the organization name, region and organization type in setup, and reviews before **Create**. The region is fixed after creation. The mobile app offers the same account verification and region choice (pp. 9–16, 19–22).
- The top-right profile icon opens **My Account**, **About VORTEX** and **Sign Out**. The **My Account** sections are **Profile** for username, password and registered email, **Preferred Language** for display language, **Notification Center** for personal notifications, and **API Key Management** for integration credentials. Keep keys in the authorized credential store. **About VORTEX** exposes version and legal links (pp. 23–27).
- **System > Organization Details** lets permitted users change the name. Only the owner can transfer ownership or delete the organization. Deletion requires all devices to have been deleted first. Device deletion removes associated stored footage (pp. 39, 89).
- **System > Reseller Management** manages the service provider association and access. **System > Single Sign-on Configuration > View tutorial** opens setup instructions for Microsoft Entra and Okta. **System > Audit Log** is for owners/admins and shows activity, account, time, IP and location for up to one year (pp. 96–98).

## Roles and invitations

- On paid plans, **Users > Role Settings** configures two independent scopes. Organization roles govern organization-level features (defaults Owner, Admin, Member). Device access roles govern individual camera operations, such as live view and playback (defaults Supervisor, Viewer). A member's title alone does not establish their access to a device. A custom role can only include permissions the assigner has, and devices can only be granted by someone with access. The built-in Admin role cannot be removed (pp. 21, 55–57).
- In the web portal, **Users > Invite User** takes name, email, organization role and language. Choose **Invite & Setup**, select the devices, assign each device's access role, then **Select**. The recipient accepts the email invitation and signs in. Open an existing user to edit access. Invitations are a portal action. The manual lists a 10-account limit for xLite and says invited users receive Admin permissions without custom roles (pp. 19–22, 55–57).
- For a missing menu or camera, inspect the active organization first, then confirm organization-level permission, the specific device's access role, and the relevant license.

## MFA and the privacy switch

- **My Account > Multi-factor Authentication** on xStd/xPro uses authenticator-app TOTP. Enter the account password, scan the QR code in the authenticator, enter its six-digit code and **Confirm**. Mobile uses **My Account > Set Up MFA** and displays a setup key. Keep the QR, key and codes private (pp. 24–25).
- Owner/admin **System > Organization security > Require MFA for all users in organization > Confirm** forces users without MFA into setup at the next VORTEX-account login. SSO MFA is controlled by the identity provider. When a user loses access, owner/admin can use **Users > user > More > Reset MFA** to let them set it up again (p. 98).
- **System > Global Device Settings > Smart Privacy Switch** controls Facial Recognition and License Plate Recognition after an owner/admin accepts the AI Analytics terms. Disabling Facial Recognition removes facial data collection, hides the device rule and Profile Search, deletes existing profiles, stops relevant event logs and leaves configured face alarms ineffective. Confirm the consequences before changing it (pp. 95–96).

## Plans, entitlements and service interruptions

| Plan or license | What to check |
| --- | --- |
| xLite | Basic free organization. The manual lists a maximum of 10 accounts. Standalone VSS onboarding is xLite-only. |
| xStd | Manual lists unlimited users, channels and sites, with 5 GB Cloud Archive per camera. Cloud Backup requires its own add-on. |
| xPro | Includes xStd scope and 30 GB Cloud Archive per camera. Manual marks AI Hub and Profile Search as xPro-only. Check individual camera capabilities, especially Essential vs Premium, separately. |
| Pre-Bundle Kit | Adding a bundled camera auto-activates one year of xPro. In year two the manual allows renewing xPro or changing to xStd. |
| Add-ons | Cloud Backup requires an active xStd/xPro camera license (retention options 30, 60, 90, 120, 180 or 365 days). Advanced AI Bundle requires an active xPro camera license (Think Alert, PPE and Fall Detection in this manual). Speaker license enables speaker management and audio actions. |

The license chapter describes auto-upgrade from xLite within the same organization when an xStd/xPro camera license activates or a pre-bundled device is added. Its broad upgrade summary mentions AI Hub, while the AI Hub chapter marks it as xPro-only. Inspect actual entitlement before promising an AI feature (pp. 58, 72, 99–101).

- **System > License Information** on xStd/xPro shows license types, quantities and status. An unlicensed camera or an expired camera license can put the entire organization in a 30-day **Grace Period**, with core functions initially available. If unresolved, **Renewal Overdue** disables live, playback, AI Hub, alarms, cloud upload and event processing, plus all add-ons. An expired add-on stops immediately even if the base service is in grace. Check the base and add-on statuses when multiple devices or features stop together (pp. 100–101).
- **Grace Period / Renewal Overdue banner > downgrade** only proceeds after all organization licenses have expired and the current xLite checklist is satisfied. The portal supplies the actual checklist. Review service and retention consequences with the organization owner before a downgrade (p. 102).
