# Events, alarms and notifications

Page citations refer to the manual identified in [VORTEX operations](../SKILL.md).

## Read past events

1. Open **Message Center**. Select **Device** group, **Event type** and **Time frame**. For access or sensor events, use **Associate group**. Click the blue **Search**.
2. Select a result to see its details and associated video. Compare the event time with the client and camera clocks before cross-checking the timeline. Use **Archive** to keep an authorized clip, then find it in **Archive**.
3. Event buckets are **Device** (camera/NVR detections and VCA), **System** (health, offline, firmware, disk and recording issues), **Access** (access-control integration) and **Sensor** (smart-sensor integration). Access and sensor types require paid plan support and their corresponding integrations. The list depends on configured triggers and the selected criteria (pp. 79–80).

## Route a future event to people or devices

An event is the detection or status change. An alarm rule maps eligible events and sources to scheduled actions. An account's notification settings and a rule's snooze affect delivery. Search filters change what you see in a review. Configure device detection itself under [Devices](devices.md).

- Owner/admin **System > Alarm Management > Add alarm** proceeds through event/issue, source(s), action(s), schedule, and review. Click **Add** and check the rule's **ON/OFF** state. Verify the configured sources, actions and schedule in the saved rule. **Audio deterrent** is an action for eligible audio equipment and can cause a physical broadcast (pp. 89–92, 114–115).
- **System > Alarm Management > alarm's snooze icon** sets a duration. The indicator shows when snoozed. Click the icon again or use the right panel to resume early (p. 93).
- **Message Center > rule's snooze button** selects a schedule and scope (self or whole organization). The manual says supervisor and above can snooze for the organization. The upper-right snooze list includes rules affecting the current user, including organization-wide snoozes set by others. The mobile equivalent is under **Message**. A snoozed notification is suspended; the event log remains searchable (pp. 81–82).

## Troubleshoot a missing alert

- Find the event in **Message Center** and check time/zone, source and type. If it is absent, verify the device is online, the rule exists and is enabled, scene geometry and detection conditions apply, and the relevant feature/license and integrations are available. **System > Global Device Settings > Event Delay** controls how long a device must remain offline before a **Device Offline** event (3, 5, 10 or 15 minutes) (pp. 45–52, 79–80, 94).
- If the event is present but the notification is missing, check the rule's enabled state, sources, actions, schedule and relevant snoozes. Check **My Account > Notification Center** for account delivery settings. For widespread failure, check **System > License Information** for base or add-on restrictions (pp. 26, 81–82, 89–93, 101).
