# Devices, detection and peripherals

Page citations refer to the manual identified in [VORTEX operations](../SKILL.md).

## Bring a device online

- **Devices > Add Device** uses the Device ID/MAC for a direct VORTEX camera. Mobile can scan the device QR or enter the MAC manually, and can reopen onboarding via **organization icon > + Add Devices**. Check that the device appears in the intended organization and group (pp. 11–16).
- Before adding a VIVOTEK NVR, use the recorder's web or local UI at **System > Cloud Service > VORTEX Connect** to enable the service and obtain its ID. Add it in the portal or app. **Use the same settings as the NVR** inherits its name and time zone. Choose the device group in VORTEX either way. With the option off, set name and time zone in VORTEX. On **Add**, check that attached channels appear (p. 17).
- For VSS, use a standalone server and an xLite organization. In the VSS client, **Settings > VORTEX Connect** must show **Connected** before the Device ID is usable. In **Devices > Add Device**, enter that ID or use the mobile QR scanner. Verify the device in VORTEX and **Bound** in the VSS client. On **Disconnected**, check internet connectivity. CMS substations are excluded (pp. 17–18).

## Inspect and change device settings

- **Devices** offers List, List with snapshot and Grid. Hover the MAC in a list or use **…** in grid for **Settings**, **Move to**, **Video content analysis** and **Delete**. Confirm the physical device and organization before moving it or changing its configuration. Deleting a camera or pressing its physical reset button removes it from the organization and removes associated SD/cloud videos according to the manual (pp. 16, 39).
- **Settings > System > Device Information** shows identity, group, firmware and time zone, plus direct-camera license, storage, IP and SD status. Here cameras can reboot or restore factory defaults and VSS can restart its service. **System > Firmware Update** checks versions. **Remote support** gives VORTEX support temporary access. **Installation** sets image orientation, rotation and power-line frequency. **NVR Settings** embeds the recorder UI. An NVR-connected camera has a smaller set of actions including its own settings webpage (pp. 39–43).
- Direct camera **Media** includes image settings, focus, privacy mask, audio and RTSP subject to model support. Plate enhancement can darken the image. **Image Focus Adjustment** supports manual or autofocus where available. **Audio Settings** changes whether audio is recorded. **Detection > Audio Detection** uses a threshold and trigger condition. **Tampering Detection** reports camera interference. **DI/DO** configures normal input as High/Low and output as Grounded/Open. Check the connected device before changing its polarity (pp. 40, 43–45, 53–54).
- **Recording & Storage > Cloud Backup** enables cloud redundancy when an eligible camera and active add-on are present. Choose a schedule via the dropdown or drag the schedule grid. Device recording/retention, cloud backup and manually saved Archive clips have different controls and purposes. Inspect device storage status, entitlement and the scheduled time if an expected backup is missing (pp. 40, 54, 83–84, 100–101).
- **System > Global Device Settings > Auto Firmware Update** schedules regular updates for direct-to-cloud cameras and NVRs with a minimum two-hour window. A firmware operation or reboot can interrupt the device (pp. 40–42, 94).

## Configure camera detection

1. For a direct VORTEX camera, open its VCA icon under **Devices**, or use **Settings > Detection > Video Content Analysis > Add**.
2. Check eligibility. **Built-in** includes intrusion (enter/leave an area), line crossing, loitering (remain in an area), missing object (removed) and unattended object (left behind). **Activated by License** lists licensed add-ons ready for configuration. **Requires License** lists additional eligible options. Essential supports up to five VCA rules per camera and Premium up to ten.
3. Choose the event type and draw or configure its area or line. Green shows the effective area for people, purple for vehicles. Select **People** or **Vehicle** at upper right for up to 100 recent trajectories to guide placement. Confirm the saved rule on the camera before using it in an alarm or Scene Search.
4. Add-on examples include PPE (hard hats and reflective vests), fall (lying/sitting motionless for several seconds), and Think Alert (natural-language rule for a person or vehicle). PPE and Fall Detection cannot be active together. For licensing, use **Contact Reseller** and confirm entitlement in the portal before enabling.
5. Use [events and alarms](events-alarms.md) for notification actions, and [investigations](investigations.md) for search using detection metadata.

See pp. 45–52, 59–63, 89–92 and 100.

## Network speakers and bridge

- AU-003/AU-004 require a licensed speaker and an RX9502 converted to a VORTEX Cloud Bridge on the same LAN. Conversion disables the RX9502's original video receiver and decoder functions. The manual lists RX9502 firmware `4.6.101.2.v08050800` and a workflow via Shepherd > RX9502 web UI > **System > Maintenance > Import**. Verify the current model-specific firmware and approved setup guide before converting an operational receiver (pp. 103–107).
- In VORTEX use **Add devices > Bridge device** with the RX9502 MAC. Inspect **Devices > Bridge > Settings** for name, time zone and firmware. Select the bridge, then under **Connected devices > Add**, select the discovered speaker, authorize the device and add it. Select the speaker, then **Associated cameras** in the right panel and verify the displayed associations. Bridge support can also expose a remote power cycle on compatible L2/Lite PoE switches, which interrupts connected devices (pp. 105–110).
- For manual talk-down on the web portal, go to the associated camera in live **View**, use the microphone dropdown to select the speaker, then click the mic. Check the state (connecting, active with waveform, or unable to connect). This sends your live audio to the site. Confirm the selected output and authorization before starting (pp. 105, 110–111).
- For recordings, select the speaker and use **Audio > Manage > Manage audio file**. Speaker storage accepts up to ten WAV/MP3 files, 4 MB total. The Play control can test an uploaded file. In **System > Alarm Management > Actions > Audio deterrent**, select the speaker and file. On a supported two-way-audio xPro camera, the camera audio file feature has separate limits of two WAV files, PCM S16LE at 8 kHz mono, 2 MB each (pp. 44, 112–115).
