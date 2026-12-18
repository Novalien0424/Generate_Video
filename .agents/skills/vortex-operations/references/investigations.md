# AI search and investigations

Page citations refer to the manual identified in [VORTEX operations](../SKILL.md). The product 3.12.5 manual marks AI Hub as xPro-only and initially beta. Open **AI Hub** and use its feature drop-down. Feature availability also varies by camera and license (pp. 58–59, 100).

## Find a person or vehicle in recordings

- **AI Hub > Deep Search** searches object metadata derived from recordings. The new interface defaults to **People**, all devices, last hour. Choose **People** or **Vehicles**, time range and devices in the top bar. Under **Advanced Filters**, pick **Scene Search** to match an existing intrusion, loitering or line-crossing rule, or **Attribute Search** to narrow by appearance. The manual lists person gender, age, upper/lower clothing color, backpack and hat; vehicle type and color, with color unavailable for motorcycles and bicycles (pp. 58–63).
- Essential and Premium cameras both detect/track objects. Premium extracts attributes. The manual says VORTEX Connect PRO does not support Deep Search. When a filter is absent, first confirm device support, license, object type and whether the relevant scene rule or recognition feature is configured (pp. 58–62).
- Each card shows an object best shot alongside a scene image, camera, timestamp, path and tracking duration. People results offer **All** and **Face** views. Open a card to review its recording. Vehicle results can include a recognized plate when that feature is enabled (pp. 59–63).
- To follow a legacy walkthrough, use **Back to Original Deep Search** at the top right. Set criteria in the left panel, hit **Search**, and open the scene image for playback. Use the person snapshot for **Re-Search**. Its visual reference matches candidates across the selected cameras; where both face and full-body snapshots exist, the white bar below the image toggles them, and face features can help the match (pp. 60–64).
- Start with the right cameras and a time interval that covers the incident. Confirm recording and the selected time in **View**, then broaden time or omit filters if nothing appears. Compare settled results using the same cameras, time range and filters. Play the relevant segment before treating an AI match as confirmed.

## Search in natural language or inspect detected events

| Feature | What it does and where to start |
| --- | --- |
| **Think Search** | **AI Hub > Think Search** uses a natural-language query against recorded footage. Describe one person or vehicle with visible details, action and optional context. Small objects, several people in one query and action-heavy scenes reduce precision. The manual lists Simplified Chinese and English among supported languages; use the live language support for the requested locale. |
| **Think Alert** | **Devices > camera > Detection > Video Content Analysis** configures a natural-language detection rule for future events. Requires an eligible camera and Advanced AI Bundle. The manual describes a single person or vehicle as the detection target. Use [events and alarms](events-alarms.md) for routing the event to recipients or actions. |
| **Event Insight** | **AI Hub > Event Insight** summarizes AI-detected events. Wait for data to be ready if prompted. VORTEX Connect events lack a best shot, detection area/line and path; the manual lists Archive and Send Feedback as their available actions. NVR event sources lack **Add to case**. |

See pp. 46–52, 65–67 and 100.

## Keep a case or reuse a known profile

- **Case Vault** is a case workspace for clips, best shots and notes. Open it from the upper right of Deep Search. On a result choose **More > Add to case > New case** or **Existing case > Add**. For several results, tick their checkboxes, open the selection tray at upper right, review the thumbnails, then **Add to case**. The tray's delete icon removes a candidate from that selection. Verify inclusion in Case Vault before exporting a PDF case report, best shots or videos. The browser downloads the exported files for authorized distribution (pp. 67–71).
- **Profile Search** is xPro and uses reusable facial reference images or plate IDs. For a person, go to **Profile Search > Create Profile**, upload an authorized face image, enter name/note/tag and **Create**. **Save to Existing Profile** appends a reference. For vehicles, select **Create Vehicle Profile** or **Create multiple profiles** and enter plate details. Plates uniquely identify profiles. In **Deep Search > result More > Add to Profile**, use the result face or plate to create a profile or add to one (pp. 72–76).
- **Profile Search > profile > Records** sets cameras and time for the profile search. The photo tab shows matching face or plate shots over a month. On a people profile use **Save to reference photos** (maximum six per profile) to retain a clear match, or **Not this person** to mark a mistaken match and run the updated search. Records can use several reference images, including authorized uploads (pp. 76–78).
- Profile Search uses persistent sensitive data. Apply the organization policy before uploading, changing, or exporting. If missing, inspect the plan, role and **Smart Privacy Switch**. Disabling Facial Recognition deletes existing profiles according to the manual (pp. 72, 95–96).
