ALTER TABLE submission ADD COLUMN
    tests_ok INTEGER CHECK (tests_ok IS NULL OR tests_ok IN (0, 1));
