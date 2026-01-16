# Funnel Specification

## 1. Business Question
What is the conversion rate and time-to-convert through the marketing-to-sales funnel for marketing qualified leads (MQLs)? Specifically, we want to measure the effectiveness of the lead generation and sales engagement process, identifying drop-off points and opportunities for improvement. This helps understand how many leads progress from initial contact to closed deals and how long it takes.

## 2. Unit of Analysis
Primary unit: `mql_id` (unique identifier for each marketing qualified lead). Each row in the analysis base represents one MQL, with associated attributes from the MQL dataset and matched closed deal information if applicable.

Secondary unit: `seller_id` for seller-level analysis, but only where applicable (e.g., in won deals).

## 3. Funnel Stages and Exact Rules
Based on available columns in the dataset:

- **Stage 1: MQL Created** - All MQLs in the dataset (first_contact_date is not null). This represents leads that have been qualified for sales outreach.
- **Stage 2: Sales Engaged** - MQLs where sales representatives have been assigned (sdr_id is not null or sr_id is not null). This indicates active sales engagement.
- **Stage 3: Won** - MQLs with a won_date (won_date is not null). This represents successfully closed deals.
*No Stage 4: Lost* — The dataset does not contain a reliable lost indicator (no lost_date or status). Only MQLs and closed wins are observed. All non-won leads are simply not observed as lost.

## 4. Counting Method
- Unique `mql_id` per stage (no double-counting).
- Sequential funnel: A lead must pass through earlier stages to be counted in later ones (e.g., to be "won", it must have been engaged).
- Non-sequential option: For segment analysis, we may count stage presence independently if specified.

## 5. Time Windows
- 30-day conversion: From first_contact_date to won_date ≤ 30 days.
- 60-day conversion: From first_contact_date to won_date ≤ 60 days.
- 90-day conversion: From first_contact_date to won_date ≤ 90 days.
- These windows are chosen based on typical sales cycles for B2B marketing funnels, allowing us to assess conversion velocity.

## 6. Attribution and Duplicates Policy
- In Phase 1, closed deals were deduplicated by selecting the earliest won_date per mql_id to handle any potential multiple wins.
- Left join ensures each MQL appears once, with closed deal info if matched.
- No additional attribution rules needed as the dataset is already at MQL level.

- No explicit "lost" date or status; lost outcomes are not present in the dataset. Only MQLs and closed wins are observed.
- No engagement start date, so time-to-engage cannot be calculated.
- Limited segment data for some MQLs (e.g., business_segment only available for won deals).
- Improvements: Add engagement timestamps, lost reasons, and more detailed lead scoring data.

## 8. Definitions Glossary
- **MQL (Marketing Qualified Lead)**: A lead that has been deemed ready for sales follow-up based on marketing criteria.
- **SDR (Sales Development Representative)**: Initial sales contact person.
- **SR (Sales Representative)**: Closer or account executive.
- **Won**: A deal that has been successfully closed.
- **Conversion Rate**: Percentage of leads progressing from one stage to the next.