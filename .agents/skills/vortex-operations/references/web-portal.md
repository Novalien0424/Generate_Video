# English web portal field notes

Verified in the authorized demo on 12 December 2026. A visible control establishes its label. Access and results still depend on the active organization, role, plan, model and recordings.

## Pick a starting point

| Operator knows | Open | Check |
| --- | --- | --- |
| Site and time | **View** → group → camera → **Select the time** → **Apply** | Wait for **PLAYBACK** and the requested time. **Jump to now** returns to **LIVE**. |
| Site, floor or device | **Floorplans** → search → select a plan under the site | A plan shows location and device details. Check that someone has configured one. |
| Trigger or rule | **Message center** → event category → **Device**, **Event type**, **Time frame** → **Search** | Inspect the row and associated recording. A trigger alone cannot tell you what happened. |
| Words describing a person or vehicle | **AI Hub** → **Think search** | Check camera, range and the recording behind a possible match. |
| Object attributes or configured scene | **AI Hub** → feature dropdown → **Deep search** | Check object type, time and devices. **Back to original Deep Search** opens the earlier interface. |
| Detected events to investigate | **AI Hub** → **Event insight** | Check source support and whether data is ready. A **Think alert** instead concerns future events. |
| An existing clip | **Archive** → **Search file name**, or select devices and time and press **Search** | Check the footage time separately from the date archived. |

## Limit a search to one camera

In **Message center → Device event** or **AI Hub → Think search**, open **All devices**. If the entire list is selected, clear the checkbox beside **Site**. Click the site’s **name** to open its cameras. Scroll if needed and tick the box beside the intended thumbnail. Look for **1 device is selected**, then click **Select**. Verify the device name in the filter. In the tested picker, pressing the camera’s name alone left the count at zero and **Select** disabled.

- In **Device event → Time frame**, the first day you pick sets the start and clears the end. For a single day click the same date twice. Check both dates. Type **Start time** and **End time** independently in `HH:MM:SS`. Choose **Apply**, then **Search**. Old rows can remain until Search runs. Check the camera and event time before opening **Playback**.
- In **Think search → Smart timeframe → Customized**, **Specific time** has separate start and end calendars. For a single day, choose it once on each side. Use each calendar’s hour and minute menus. Check both pairs and choose **Apply**. Submit with the magnifying glass or Enter. On a results page, changed filters can require **Update results**. Counts and order can change between searches. Identify the candidate by camera and timestamp.
- In **Archive**, **Search file name** narrows the returned set as you type. Open the matching tile, choose **Information** and read **Date of footage** for the recording start. **Date of archived** is the save time. A time-like string in a filename need not match either exactly.

## Show only active cameras for a session

Use **Customized view** → **+**. Start a fresh draft. Expand each site, select individual camera thumbnails, and choose a layout. A site checkbox can add offline devices. Watch for actual moving pictures and advancing clocks. A thumbnail, **no snapshot**, or the first few seconds of a spinner cannot establish stream health. In this test four cameras from three sites played together in an unsaved 2×2 draft.

To discard your own draft choose **Cancel** → **Leave** and check the view list. **Stay on this page** keeps the draft open. Use **Save** only to retain a requested layout. For one camera, double-click its tile in **View**. **Devices → Delete** removes the camera and associated recordings (manual p. 39). It cannot temporarily hide a tile. If a prior layout loads a resource with **Access denied**, respect the denial and verify the assigned permissions for that resource.

## Read the evidence

- In **View**, choose a camera, then the calendar below the picture and the day. The Time field accepts a typed 24-hour value including seconds. Replace its whole value and check the result before **Apply**.
- The View time picker and navigation clock can use client time while the overlay in a camera image shows camera time (p. 28). In one test the same scene at 23:04 client time read 07:04 on the image. **Message center** has **Client time** and **Local time** columns. Offsets varied by site. Confirm date, time zone and daylight saving for each source. The event, first frame of playback and action in frame can have different times.
- **Previous event** and **Next event** navigate events for the selected camera. **Play only events** changes playback behavior. Neither selects a particular object. The live labels **Rewind 10 seconds** and **Forward 10 seconds** disambiguate the duplicate direction in manual p. 29. On the tested build the triangle with a bar is **Next frame**. The double arrow to its right is **Jump to now**. Check for **LIVE** after using it. Manual p. 28 shows an older Live control.
- For a bounded **Think search**, select the camera as above. Under **Smart timeframe** choose **Customized**, set both dates and times and **Apply**. Check the final range after submitting. On the tested build the displayed end seconds changed on submission. A submitted query can appear in recent searches.
- The settled gallery can include visually similar results. Inspect the scene and its trajectory beside the object image. Hover over the scene and choose **PLAYBACK**. The object portrait can have a separate search action. Compare landmarks, motion and time before drawing a conclusion. If the player briefly displays a different time or a spinner, wait for the correct recording. [VIVOTEK AI Hub guide](https://vivotek.zendesk.com/hc/en-001/articles/47599794449945--VORTEX-Portal-AI-Hub)
- **Searchlight** opens a separate Searchlight Cloud surface. [March Networks describes the integration](https://www.marchnetworks.com/news/march-networks-launches-2026-mid-year-release-advancing-connected-intelligence-for-modern-security/) as business intelligence for cloud video. The demo exposed the embedded surface without readable workflow controls. Verify provisioning and access before promising an operation there.
