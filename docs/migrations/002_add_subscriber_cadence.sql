-- Backwards-compatible migration adding email briefing cadence choice to D1 subscribers.
-- Existing subscribers automatically retain 'weekly' (Sundays 18:00 UTC).
-- Valid values: 'weekly' | 'daily' | 'both'
ALTER TABLE subscribers ADD COLUMN cadence TEXT NOT NULL DEFAULT 'weekly';
