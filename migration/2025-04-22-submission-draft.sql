ALTER TABLE submission ADD COLUMN
    draft INTEGER NOT NULL CHECK (draft in (0, 1)) DEFAULT 0;
ALTER TABLE task ADD COLUMN
    enable_drafts INTEGER NOT NULL DEFAULT 0 CHECK(attach_pics IN (0, 1));
