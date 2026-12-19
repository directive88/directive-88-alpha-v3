-- Migration 003: Add double opt-in confirmation fields to subscribers table.
-- Applied live on D1 database `directive-88-subscribers` (f62f8c58-fecc-4df3-b0dd-5eb1b1fdec24).
-- Safe to run on existing databases; all existing active subscribers remain active.

ALTER TABLE subscribers ADD COLUMN confirm_token TEXT;
ALTER TABLE subscribers ADD COLUMN confirm_expires_at TEXT;
ALTER TABLE subscribers ADD COLUMN pending_cadence TEXT;
