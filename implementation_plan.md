# Implementation Plan - Stock News Audio-Recap Bot (V2)

This plan outlines the remaining steps to finalize the news extraction and summarization bot, with a specific focus on overcoming the obstacles identified during the MOST (Mandiri Sekuritas) scraping phase.

## Current Progress
- [x] **Project Setup**: Python environment, Streamlit base app, and Gemini/Telegram integrations are complete.
- [x] **Stockbit Integration**: Successfully scraping "Snips Terbaru" via static HTML parsing.
- [x] **Summarization Logic**: Gemini 3 Flash is correctly processing news into conversational Bahasa Indonesia.
- [x] **Messaging**: Telegram bot is sending summaries.
- [ ] **MOST Integration**: Currently unreliable due to dynamic content and PDF extraction issues.

## Revised Strategy for MOST (Mandiri Sekuritas)

> [!IMPORTANT]
> The primary obstacle for MOST is its highly dynamic, JavaScript-heavy search page which often fails to load results in headless mode.

### Phase 2.1: Advanced MOST Scraper (Target: Next 2 days)
- **API Investigation**: We will monitor network traffic on `most.co.id` to identify any internal REST APIs used for search. If an API exists, we will switch from Playwright to direct `requests` for 100% reliability.
- **Playwright Refinement**: If no API is available, we will:
    - Implement `networkidle` wait conditions.
    - Set a realistic User-Agent and viewport to bypass basic bot detection.
    - Implement a "Retry with Headful Mode" if headless fails (locally).
- **PDF Extraction Polish**: Enhance the PDF parsing logic to handle varied document layouts from Mandiri Sekuritas.

### Phase 3: Robustness & Logging (Target: Next 3 days)
- **Error Reporting**: Enhance the Streamlit "Logs" section to provide more detailed error messages when a source fails.
- **Failover Logic**: If a source fails multiple times, send a "Health Warning" to Telegram.
- **Persistent Storage**: Ensure `last_titles.json` is robust against crashes (already partially implemented).

### Phase 4: Long-term Maintenance
- **Scheduling**: Refine the background worker to be more efficient with resource usage on Streamlit Cloud.
- **Source Expansion**: (Optional) Add more sources as requested.

## Open Questions
- **MOST Search Terms**: Is "afternoon highlight" the ONLY keyword we should track, or are there others (e.g., "Daily Update")?
- **Tone Adjustment**: Should we make the "Afternoon News" section of the PDF summaries more structured or keep them conversational?

## Verification Plan
1. **MOST Test Case**: Run `test_scraper.py` against the MOST search page at different times of day to ensure consistency.
2. **End-to-End Test**: Trigger a manual refresh in the Streamlit UI to verify the full flow (Scrape -> Summarize -> Telegram).
3. **Log Check**: Verify that the background worker is correctly updating the "Last Refresh" timestamp in the UI.
